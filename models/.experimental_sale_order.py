import random
import string
from odoo import models, fields, api
from odoo.exceptions import ValidationError


class SaleOrder(models.Model):
    # Не создаем новую таблицу, а дописываем колонки в существующую таблицу заказов:
    _inherit = 'sale.order'

    # Почему Many2one?
    issuing_officer_id = fields.Many2one(
        'hr.employee',
        string = 'Ответственный за выдачу товара',
        required = True
    )

    def _get_default_new_field(self):
        """
        Создает случайный набор букв длинной 10 символов.
        """
        letters = string.ascii_letters
        return ''.join(random.choice(letters) for i in range(10))


    new_field = fields.Char(
        string = 'New Field',
        # compute - вызывает метод при обращении к полю.
        # Необходимо циклом проходиться по всем записям self.
        # compute работает на уровне БД и при любом доступе - через API,
        # интерфейс и.т.д.
        # compute + store=True работает как onchange, поэтому либо одно,
        # либо другое.
#        compute="_compute_new_field",
#        inverse="_inverse_new_field",
        # Поле сохраняется в БД, а так же можно искать по полю в БД.
        store=True,
        # Позволяет пользователю редактировать в интерфейсе:
        readonly=False,
        # default - случайный набор букв, при создании Quotation.
        default = _get_default_new_field
    )

    # Так как _get_default_new_field кажый раз создает разные значения,
    # то мы начальное значение сохраняем, чтобы сравнивать с ним,
    # если совпадения нет - значит, это не значение по умолчанию.
    # _init_default_new_field_value = fields.Char(
    #     readonly=True,
    #     default = new_field
    #     )

    # date_order соотвествует полю Quotation Date.
    # Обращение к другим полям - через record.имя_поля.
    # Поля, перечисленные в depends - это поля, изменение которых
    # запускает эту функцию:
    # order_line.product_id - изменили продукт в строке.
    # order_line.product_uom_qty - изменили количество.
    @api.depends('date_order', 'order_line.product_id', 'order_line.product_uom_qty')
    def _compute_new_field(self):
        """
        Срабатывает при изменении поля date_order (Quotation Date).
        """
        for record in self:
            date_str = self.date_order.strftime('%d/%m/%Y %H:%M:%S')
            total = self.amount_total # Добавить or 0.0? А зачем?
            self.new_field = f"{date_str} + {total:.2f}"


