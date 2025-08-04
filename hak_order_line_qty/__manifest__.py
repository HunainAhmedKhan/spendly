# -*- coding: utf-8 -*-
{
    'name': "hak_order_line_qty",

    'summary': """
        OrderLines qty""",

    'description': """
        OrderLines qty
    """,

    'author': "HAKTechnologies",
    'website': "https://www.HAKTechnologies.com",
    'license': 'AGPL-3',
    'images': ['description/icon.png'],

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/16.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.4',

    # any module necessary for this one to work correctly
    'depends': ['base', 'sale', 'purchase','stock','account','point_of_sale', 'product'],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
        'views/views.xml',
        'report/sale_order_report.xml',
    ],

}
