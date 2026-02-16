# -*- coding: utf-8 -*-

{
    'name': 'Open HRMS Resignation',
    'version': '17.0.1.0.0',
    'category': 'Human Resources',
    'summary': 'Manages the resignation process of the employees',
    'description': """This module helps to create and 
     approve/reject employee resignation requests""",
    'author': 'ATEES Industrial Training Pvt Ltd',
    'company': 'ATEES Industrial Training Pvt Ltd',
    'maintainer': 'ATEES Industrial Training Pvt Ltd',
    'website': '',
    'depends': ['hr', 'hr_employee_updation', 'mail', 'hr_contract'],
    'data': [
        'security/hr_resignation_security.xml',
        'security/ir.model.access.csv',
        'data/ir_sequence_data.xml',
        'data/ir_cron_data.xml',
        'views/hr_employee_views.xml',
        'views/hr_resignation_views.xml',
    ],
    'images': ['static/description/banner.jpg'],
    'license': 'LGPL-3',
    'installable': True,
    'auto_install': False,
    'application': True,
}
