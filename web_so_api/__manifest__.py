# -*- coding: utf-8 -*-
{
    'name': "HM API",

    'summary': """
        HM API Integration""",

    'description': """
        HM API Integration
    """,

    'author': "HAK Technologies",
    'website': "http://www.haktechnologies.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/13.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '16.13',

    # any module necessary for this one to work correctly
    'depends': ['base', 'sale','sale_management'],

    # always loaded
    'data': [
        'security/ir.model.access.csv',
        'views/views.xml',
        'views/sale_view_inh.xml',
    ],

}
