{
    'name': 'oodo_akel-la',
    'version': '18.0.1.0',
    'category': 'Sales',
    'summary': 'Custom fields and logic for Sale Orders',
    'author': 'akel-la',
    'depends': [
        'sale',
        'hr',
    ],
    'data': [
        'views/sale_order_views.xml',
        'report/sale_report_templates.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}