{
    'name': 'Hii POS Report',
    'version': "18.0.1.0.0",
    'category': 'Sales/Point of Sale',
    'sequence': 40,
    'author': "HAKTechnologies",
    'summary': 'Slip for shops and restaurants',
    'description': "",
    'depends': ['base','point_of_sale'],
    'data': [
                'views/views.xml',
            ],

    'assets': {
        'point_of_sale.assets': [
            'Hii_POS_Report/static/src/xml/Screens/ReceiptScreen/pos_order_slip.xml',
            'Hii_POS_Report/static/src/js/*.js',
        ],
    },
    'license': 'LGPL-3',

}