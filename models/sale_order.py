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

    # Храним default значение new_field
    default_new_field = fields.Char(store = False)
    # Мы в режиме авто изменения?    
    is_auto_change_mode = fields.Boolean(store = False, default = True)
    # Последнее значение date_order:
    last_date_order = fields.Char(store = False)
    my_debug = fields.Char(store = False)


    @api.onchange('order_line', 'date_order', 'amount_total')
    def _onchange_date_or_lines(self):
        """
        Любое из следующих изменений:
        Quotation Date (date_order)
        Товары (order_line).
        """
        # При любом изменении Quotation Date
        # отработает onchange и атрибут сохранит значение:
        self.last_date_order = self.date_order

        # (не будет работать, если default значение поля new_field
        # может принимать значения вроде: False, "", None, и.т.д.)
        # Если нет сохраненного default значения:
        if not self.default_new_field:
            # Значит, этот onchange сработал первый раз, поэтому:

            # 1) Присвоим значение:
            self.default_new_field = self.new_field
            # 2) Изменим флаг - последующие вызовы onchange будут 
            # автоматически изменять new_field:
            self.is_auto_change_mode = True 
            # 3) Выйдем, чтобы автоматически ничего не менять:
            return 

        # Если мы здесь - значит, это точно не первый запуск onchange.

        # Если НЕ в режиме авто изменения поля:
        if not self.is_auto_change_mode:
            # Значит - никаких изменений, выходим:
            return 

        # Во всех остальных случаях - изменяем:
        date_str = self.date_order.strftime('%d/%m/%Y %H:%M:%S')
        self.new_field = f"{date_str} + {self.amount_total:.2f}"


    @api.onchange('new_field')
    def _onchange_new_field(self):
        """
        Изменение new_field - ручное или автоматическое.
        """
        # Нужно понять - new field изменили вручную или автоматически:
        date_str = fields.Datetime.to_datetime(self.last_date_order).strftime('%d/%m/%Y %H:%M:%S')
        calculated_new_field = f"{date_str} + {self.amount_total:.2f}"
        # (не будет работать, если польователь введет значение new_field,
        # которое будет совпадать с автоподстановкой - тогда будем считать,
        # что пользователь хочет вернуть режим авто подстановки)
        # Если текущее значени new_field:
        # НЕ совпадает с тем, что подставляется автоматически
        if self.new_field != str(calculated_new_field):
            self.my_debug = f"new_field: {self.new_field} != calcutated_new_field: {calculated_new_field} "
            # Значит, это ручной ввод пользователя.
            # Изменяем флаг, чтобы отключить авто подстановку:
            self.is_auto_change_mode = False
            return
        # В противном случае:
        else:
            # Пользователь снова хочет включить режим автоподстановки:
            self.is_auto_change_mode = True


    def _check_new_field_length(self):
        """
        constarins - вызываестя в момент записи в БД,
        работает и в API и в браузере.
        """
        for record in self:
            if record.new_field and len(record.new_field) > 30:
                raise ValidationError(_("Длина текста должна быть меньше 30 символов!"))




