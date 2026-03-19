import random
import string
from odoo import models, fields, api
from odoo.exceptions import ValidationError

class SaleOrder(models.Model):
    # Не создаем новую таблицу, а дописываем колонки в существующую таблицу заказов:
    _inherit = 'sale.order'


    # Ответственный за выдачу:
    issuing_officer_id = fields.Many2one(
        'hr.employee',
        string = 'Ответственный за выдачу товара',
        required = True
    )


    def _get_default_new_field(self):
        """
        Создает случайный набор букв длинной 10 символов (требование ТЗ)
        """
        letters = string.ascii_letters
        return ''.join(random.choice(letters) for i in range(10))


    # Новое текстовое поле со значением по умолчанию:
    new_field = fields.Char(
        string = 'New Field',
        compute="_compute_new_field",
        inverse="_inverse_new_field",
        store=True,
        readonly=False,
        default = _get_default_new_field
    )

    # @api.onchange('order_line', 'date_order')
    # def _onchange_new_field_dynamic(self):
    #     """
    #     Меняет 'New Field' при изменении продуктов или даты заказа.
    #     Формат: 15/03/2026 16:33:53 + 8287.50
    #     """
    #     # Проверяем, есть ли дата (дата ставится автоматически):
    #     if self.date_order:
    #         # Форматируем дату:
    #         date_str = self.date_order.strftime('%d/%m/%Y %H:%M:%S')
    #         # Форматируем новое значение:
    #         new_value = f"{date_str} + {self.amount_total:.2f}"
    #         # Если:
    #         # 1) В поле 10 символов.
    #         # 2) Сумма заказа == 0.
    #         # Дата совпадает с default значением:
    #         # Ничего не делаем.
    #         is_default = (
    #             self.new_field and
    #             len(self.new_field) == 10 and
    #             self.new_field.isalpha()
    #             )

    #         # Если пользователь добавил или изменил дату - обновляем.
    #         if not is_default or self.order_line or self.amount_total > 0:
    #                 self.new_field = new_value


    @api.depends('order_line', 'date_order', 'amount_total')
    def _compute_new_field(self):
        for order in self:
            # Если:
            # 1) В поле 10 символов.
            # 2) Сумма заказа == 0.
            # Дата совпадает с default значением:
            # Ничего не делаем.
            is_default = (
                order.new_field and
                len(order.new_field) == 10 and
                order.new_field.isalpha()
             ) 
 
            # 2. Если поле пустое (совсем) ИЛИ это дефолтные буквы — 
            # и при этом пользователь УЖЕ взаимодействует с датой или строками
            # (проверяем наличие строк или если дата изменена)
            
            # ВАЖНО: Мы обновляем ТОЛЬКО если это дефолт или пустота.
            # Если там уже формат "Дата + Сумма" (длина > 10) или ручной ввод — не трогаем, 
            # пока не изменятся зависимости.
            if is_default or order.new_field:
                if order.order_line or order.amount_total > 0:
                    if order.date_order:
                        date_str = order.date_order.strftime('%d/%m/%Y %H:%M:%S')
                        total = order.amount_total or 0.0
                        # Форматируем новое значение:
                        order.new_field = f"{date_str} + {total:.2f}"
            # Если мы обновляем уже существующий счет:
            elif order.new_field and " + " in order.new_field:
                if order.date_order:
                    date_str = order.date_order.strftime('%d/%m/%Y %H:%M:%S')
                    total = order.amount_total or 0.0
                    order.new_field = f"{date_str} + {total:.2f}"

    def _inverse_new_field(self):
        # Пустой метод inverse позволяет Odoo сохранять ручной ввод в базу,
        # не затирая его немедленно вычислением (пока не сработает @api.depends)
        pass


    @api.constrains('new_field')
    def _check_new_field_length(self):
        """
        Проверка длинные текста при сохранении.
        """
        for record in self:
            if record.new_field and len(record.new_field) > 30:
                raise ValidationError("Длинна текста должна быть меньше 30 символов.")


