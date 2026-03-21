import random
import string
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class SaleOrder(models.Model):
    _inherit = 'sale.order'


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
        copy=False
    )


    # Самое первое значение поля new_field:
    orig_new_field = fields.Char(
        store = True,
    )

    # Мы в режиме, где поле нужно автоматически заменять?
    is_auto_change_mode = fields.Boolean(
    default = True,
    # stor = false - не сохраняем поле в БД, так как в БД
    # это поле нам не нужно, но при store = False, код перестает работать.
    store = True,
    )

    # ТОЧНОЕ default значение Quotation_Date:
    initial_default_date = fields.Datetime(store=False)


    @api.onchange('order_line', 'date_order')
    def _onchange_date_or_lines(self):

        # Если мы не в режиме автозамены:
        if not self.is_auto_change_mode:
            # Значит, пользователь вручную ввел значение,
            # и нам не нужно его заменять:
            return 

        # Если в специальном поле 
        # не сохранено значение по умолчанию для Quotation Date:
        if not self.initial_default_date:
            # Значит, это первое срабатывание этого onchange.
            # Сохраняем значение, чтобы у нас было точное значение:
            self.initial_default_date = self.date_order
            
            if not self.order_line and self.amount_total == 0:
                return 

        # Если:
        # 1) Текущее значение Quotation Date == значению Quotation Date по умолчанию.
        # 2) Нет записей.
        # 3) Сумма == 0.
        if self.date_order == self.initial_default_date and not self.order_line and self.amount_total == 0:
            # Значит, пользователь еще не успел ничего вручную сделать и это первый запуск.
            # Разные default и onchange могут запускаться в разном порядке -
            # поэтому мы ничего не изменяем заканчиваем выполение функции:
            return 
        # Во всех остальных случаях:
        # 1) Изменение Quotation Date.
        # 2) Появились записи.
        # 3) Изменилась сумма: 
        else:
            # Мы изменяем new_field:
            date_str = self.date_order.strftime('%d/%m/%Y %H:%M:%S')
            self.new_field = f"{date_str} + {self.amount_total:.2f}"


    @api.onchange('new_field')
    def _onchange_new_field(self):
        calculated_new_field = f"{self.date_order.strftime('%d/%m/%Y %H:%M:%S')} + {self.amount_total:.2f}"
        # Если:
        # 1) Автоматически вычисляемое значение не равно текущему.
        # 2) Значение не является пустым (пустая строка, None)
        if self.new_field != calculated_new_field and self.new_field:
            # Значит, пользователь вручную задал значение
            # и больше оно переорпеделяться не будет.
            self.is_auto_change_mode = False
        # Если:
        # 1) Значение было задано автоматически.
        # 2) ИЛИ пользователь убрал вручную заданное значение.
        else:
            # То тогда мы снова в режиме автоматического вычисления значения:
            self.is_auto_change_mode = True

          






        # Если:
        # Первый запуск onchange.
        # Нет записей.
        # Сумма == 0.
#        if not self.is_auto_change_mode and not self.order_line and self.amount_total == 0:
            # Значит мы в первом автоматическом запуске - 
            # меняем флаг и выходим, чтобы не изменить default значение:
#            self.is_auto_change_mode = True
#            self.new_field = "Отработал первый блок"
#            return

        # Если пользователь вручную сотрет дату в интерфейсе 
        # (сделает поле пустым) и после этого добавит товар или изменит
        # количество, Odoo вызовет onchange. Если в коде нет проверки,
        # программа попытается выполнить .strftime() на пустом объекте
        # (NoneType), и пользователь увидит красное окно с ошибкой
        # сервера.

        # Если даты нет, мы не можем сформировать строку в формате
        # «Date + Total». Без этого условия в new_field может
        # записаться что-то странное или код просто упадет.

        # Если мы здесь -
        # значит, изменения в Quotation Date или записях.
        # date_str = self.date_order.strftime('%d/%m/%Y %H:%M:%S')
        # if self.date_order or self.new_field != date_str:
        #     date_str = self.date_order.strftime('%d/%m/%Y %H:%M:%S')
        #     self.new_field = f"{date_str} + {self.amount_total:.2f}"
#            self.new_field = f"Отработал второй блок {date_str}"

        # Если здесь - значит, либо в режиме авто замены, либо уже есть записи:
        # if self.date_order:
        #     self.is_auto_change_mode = True
        #     # Форматирование: Date + Total
        #     date_str = self.date_order.strftime('%d/%m/%Y %H:%M:%S')
        #     self.new_field = f"{date_str} + {self.amount_total:.2f}"


    @api.constrains('new_field')
    def _check_new_field_length(self):
        """
        constarins - вызываестя в момент записи в БД,
        работает и в API и в браузере.
        """
        for record in self:
            if record.new_field and len(record.new_field) > 30:
                raise ValidationError(_("Длина текста должна быть меньше 30 символов!"))




