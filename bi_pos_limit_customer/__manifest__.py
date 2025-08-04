# -*- coding: utf-8 -*-
# Part of BrowseInfo. See LICENSE file for full copyright and licensing details.
{
    'name': "POS Customer Limitation | POS Customer Restriction",
    'version': '16.0.0.0',
    'category': 'Point of Sale',
    'summary': "POS Limit Customer point of sales customer restriction point of sales limit customer point of sales customer limitation point of sale customer restriction allow customer load on pos customer load restriction pos customer load restriction on pos limitation",
    'description': """ 

        This Odoo App helps users to limit the automatic loading of customers into POS shop. User can tick on "Available In POS" checkbox from customer form to loading customers into POS customer list. If user created customer directly under the POS shop, "Available in POS" checkbox is automatically enabled in customer form view.

    """,
    'author': 'BrowseInfo',
    "price": 25,
    "currency": 'EUR',
    'website': 'https://www.browseinfo.in',
    'depends': ['base', 'point_of_sale'],
    'data': [
        'views/pos_config.xml',
    ],
    'assets': {
        'point_of_sale.assets': [
            'bi_pos_limit_customer/static/src/js/Screens/PartnerListScreen/PartnerDetailsEdit.js',
        ],
    },
    'license':'OPL-1',
    'installable': True,
    'auto_install': False,
    'live_test_url':'https://youtu.be/5ycmKCPWvpE',
    "images":['static/description/Banner.gif'],
}

