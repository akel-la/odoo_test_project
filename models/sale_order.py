import random
import string
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class SaleOrderStateCache(models.Model):
    """
    Отдельная таблица, чтобы:
    1) "не загрязнять" вспомогательными полями таблицу sale_order.
    2) Поля сохраняли значения между вызовами depends, onchange и.т.д.,
    3) Поля сохраняли значения при перезагрузке страницы.
    """
    _name = 'sale.order.state.cache'
    _description = 'Temporary State for Sale Order'

    # Значение поля получается автоматически - True,
    # Значение поля задано пользователем и не должно изменяться - False.
    is_auto_change = fields.Boolean(default=True)
    # При всех процессах, происходящих в начале работы - True,
    # После первых действий пользователя - False и больше не меняется.
    # (если потом потребуется, чтобы при определенных значениях new field
    # автоматически вычисляемое значение снова начало работать - это 
    # можно будет легко сделать)
    is_init_process = fields.Boolean(default=True)
    # Последнее автоматически заданное значение поля new field:
    last_auto_new_field_val = fields.Char()

    @api.model
    def _gc_unused_cache(self):
        """
        Метод, запускаемый для автоматического удаления мусора -
        флагов и скрытых полей, которые нужны были только для того,
        чтобы работать в режиме создания записей из основной таблицы.
        Есть последовательность действий, при которой записи в этой таблице
        будут созданы, хотя соответствующей записи из SaleOrder не будет.
        Для удаления мусора в таких случаях - нужен этот метод.
        """
        self.env.cr.execute("""
        SELECT id FROM sale_order_state_cache
        WHERE id NOT IN (
            SELECT state_cache_id FROM sale_order
            WHERE state_cache_id IS NOT NULL
        )
        """)
        ids_to_delete = [row[0] for row in self.env.cr.fetchall()]
        if ids_to_delete:
            self.browse(ids_to_delete).unlink()

class SaleOrder(models.Model):
    _inherit = 'sale.order'

    state_cache_id = fields.Many2one(
        'sale.order.state.cache', 
        string="State Cache",
        # Очистка мусора - если запись из основной таблицы была удалена,
        # то связанные записи-флаги тоже будут удалены.
        ondelete="cascade"
        )

    # Related поля:
    is_auto_change = fields.Boolean(
        related='state_cache_id.is_auto_change',
        readonly=False,
        store=True,
    )

    is_init_process = fields.Boolean(
        related='state_cache_id.is_init_process',
        readonly=False,
        store=True,
    )
    
    last_auto_new_field_val = fields.Char(
        related='state_cache_id.last_auto_new_field_val',
        readonly=False,
        store=True,
    )

    # Инициализация при создании или открытии:
    @api.model
    def default_get(self, fields_list):
        res = super(SaleOrder, self).default_get(fields_list)
        # Создаем запись сразу при открытии формы создания:
        cache = self.env['sale.order.state.cache'].create({})
        res.update({
            'state_cache_id': cache.id,
            'is_auto_change': cache.is_auto_change,
            'is_init_process': cache.is_init_process,
        })
        return res


    def get_default_new_field(self):
        """
        Вычисление начального значения для поля new_field.
        """
        letters = string.ascii_letters
        return ''.join(random.choice(letters) for i in range(10))


    # Ответственный за выдачу товара:
    delivery_responsible_id = fields.Many2one(
        'hr.employee', 
        string='Ответственный за выдачу товара', 
        # Обязательное поле:
        required=True
    )
    
    new_field = fields.Char(
        string='New Field', 
        default=get_default_new_field,
        # По умолчанию, при нажатии кнопки "Дублировать" - 
        # копированние значений всех полей в новую запись.
        # copy=False - будет не копирование, а вызов default при
        # дублированнии.
        copy=False,
        # Поле с атрибутом compute не предназначено для ручного ввода,
        # поэтому, чтобы ручной ввод фиксировался, добавляем:
        readonly=False,
        store=True,
        compute="_depends_date_or_lines",
    )

    @api.depends('order_line', 'date_order', 'amount_total')
    def _depends_date_or_lines(self):
        """
        Любое из следующих изменений:
        Quotation Date (date_order)
        Товары (order_line).
        Amount total.
        """
        # Если:
        if self.is_init_process:

            # Значит, это обязательный
            # автоматический вызов в начале работы.
            # onchange, depends и.т.д. у которых сработал этот if -
            # не меняют поля с default значениями.
            return

        # Если мы здесь - значит, все init уже отработали.

        # Если в режиме авто обновления:
        if self.is_auto_change:

            # Обновляем значение new field по формуле:
            date_str = self.date_order.strftime('%d/%m/%Y %H:%M:%S')
            self.new_field = f"{date_str} + {self.amount_total:.2f}"

            # Сохраняем значение последнего авто обновления:
            self.last_auto_new_field_val = self.new_field
            return

        # В противном случае:
        else:
            # Выходим, чтобы не изменять ручной ввод:
            return

    
    @api.onchange('new_field')
    def _onchange_new_field(self):
        """
        Только для обработки ручного ввода:
        """
        # Если:
        if self.is_init_process:
            # Значит, это обязательный
            # автоматический вызов в начале работы.
            # onchange, depends и.т.д. у которых сработал этот if -
            # не меняют поля с default значениями.

            # Последний автоматический вызов среди всех onchange 
            # и depends меняет значение флага:
            self.is_init_process = False

            # Последний автоматически вызываемый метод,
            # задающий значение new_field - копирует это значение
            # в переменную, хранящую последнее авто значение.
            self.last_auto_new_field_val = self.new_field
            return

        # Если мы здесь - значит, все авто вызовы уже сделаны.

        # Если значение new field совпадает с переменной, хранящей 
        # последнее автоматически генерируемое значение для new_field: 
        if self.new_field == self.last_auto_new_field_val:
            # Значит, это авто обновление, выходим:
            return
        # В противном случае:
        else:
            # Значит, это пользователь вручную ввел значение.
            # Чтобы это вручную введенно значение не изменялось - 
            # Меняем флаг:
            self.is_auto_change = False
            return 


    def _check_new_field_length(self):
        """
        constarins - вызываестя в момент записи в БД,
        работает и в API и в браузере.
        """
        for record in self:
            if record.new_field and len(record.new_field) > 30:
                raise ValidationError(_("Длина текста должна быть меньше 30 символов!"))




