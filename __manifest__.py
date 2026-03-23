{
    # Имя приложения - <odoo_мой_телеграмм_никнейм>
    'name': 'odoo_akel-la',
    'version': '18.0.1.0.0',
    'author': 'akel-la',
    'depends': [
        # sale - сам модуль, sale_management - его графическая часть.
        'sale_management',
        'hr',
    ],
    'data': [
        # Права доступа:
        'security/ir.model.access.csv',
        'data/ir_cron.xml',
        'views/sale_order_views.xml',
        'report/sale_report_templates.xml',
    ],
    'installable': True,
    # Модуль - приложение к существующему, а не самостоятельный.
    'application': False,
    'license': 'LGPL-3',
}