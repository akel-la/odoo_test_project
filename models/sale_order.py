import random
import string
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class SaleOrder(models.Model):
    _inherit = 'sale.order'


    def _get_default_new_field(self):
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
        default=_get_default_new_field,
        # По умолчанию, при нажатии кнопки "Дублировать" - 
        # копированние значений всех полей в новую запись.
        # copy=False - будет не копирование, а вызов default при
        # дублированнии.
        copy=False
    )


    @api.constrains('new_field')
    def _check_new_field_length(self):
        """
        constarins - вызываестя в момент записи в БД,
        работает и в API и в браузере.
        """
        for record in self:
            if record.new_field and len(record.new_field) > 30:
                raise ValidationError(_("Длина текста должна быть меньше 30 символов!"))


    @api.onchange('order_line', 'date_order')
    def _onchange_date_or_lines(self):
        if self.date_order:
            # Форматирование: Date + Total
            date_str = self.date_order.strftime('%d/%m/%Y %H:%M:%S')
            self.new_field = f"{date_str} + {self.amount_total:.2f}"

