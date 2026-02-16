# -*- coding: utf-8 -*-

{
    'name': 'Open HRMS Gratuity Settlement',
    'version': '17.0.1.0.0',
    'category': 'Human Resources',
    'summary': """Gratuity Settlement""",
    'description': """Employee Gratuity Settlement""",
    'author': 'ATEES Industrial Training Pvt Ltd',
    'company': 'ATEES Industrial Training Pvt Ltd',
    'maintainer': 'ATEES Industrial Training Pvt Ltd',
    'website': '',
    'depends': ['hr_payroll_community', 'account'],
    'data': [
        'security/ir.model.access.csv',
        'data/sequence.xml',
        'views/gratuity_configuration_views.xml',
        'views/hr_contract_views.xml',
        'views/hr_gratuity_accounting_configuration_views.xml',
        'views/hr_gratuity_views.xml',
        'views/hr_training_views.xml',
    ],
    'images': ['static/description/banner.jpg'],
    'license': 'LGPL-3',
    'installable': True,
    'auto_install': False,
    'application': False,
}
