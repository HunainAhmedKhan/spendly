{
    'name' : 'Custom Sales Report',
    'version': "18.0.1.0.0",
    'summary': 'Custom report for the company sales',
    'sequence': 16.1,
    'author': "HAKTechnologies",
    'category': 'Sales',
    'description': """
Custom Sales Report
=====================================
Sales report that will generate a pdf report for a sales person for specific time duration.
    """,
    'category': 'Accounting',
    'images' : [],
    'depends' : ['base',  'sale', 'point_of_sale'],
    'data': [
        'security/ir.model.access.csv',
        'wizard/salesperson_report_view.xml',
        'views/sales_report_report.xml',
        'views/report_salesperson.xml'
    ],

    'installable': True,
    'application': True,
    'auto_install': False,
}
