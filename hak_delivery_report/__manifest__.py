# -*- coding: utf-8 -*-
{
    'name': "Delivery Report",

    'summary': """
        Delivery Report""",

    'description': """
        Delivery Report
    """,

    'author': "HAKTechnologies",
    'website': "https://www.HAKTechnologies.com",
    'images': ['description/icon.png'],

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/16.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.2',
    'license': 'AGPL-3',

    # any module necessary for this one to work correctly
    'depends': ['base', 'stock', 'purchase','point_of_sale', 'sale', 'sale_management', 'account'],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
        'views/views.xml',
        'reports/delivery_report.xml',
    ],

}
