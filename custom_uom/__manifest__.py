# -*- coding: utf-8 -*-
{
    'name': "Multi UoM",
    'summary': """Allow for multi-uom""",
    'author': "Odoo PS",
    'website': "https://www.odoo.com",
    'category': 'Uncategorized',
      'version': '0.1',
    'license': 'OEEL-1',
    'depends': ['account_accountant', 'sale_management', 'mrp', 'sale_mrp', 'purchase_mrp'],
    'data': [
        'security/ir.model.access.csv',
        'views/product_template_views.xml',
        'views/product_product_views.xml',
        'views/mrp_views.xml',
        'views/sale_order_views.xml',
        'views/stock_move_views.xml',
        'views/stock_quant_views.xml',
        'views/account_move_views.xml',
        'views/stock_picking_views.xml',
        'views/purchase_order_views.xml',
        'views/stock_return_picking_views.xml'
    ],
    'assets': {
        'web.assets_backend': [
            'custom_uom/static/src/**/*'
        ]
    }
}
