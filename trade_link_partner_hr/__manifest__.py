{
    'name': 'Trade Link Partner HR',
    'version': '17.0.0.0.0',
    'category': 'Extra Tools',
    'summary': 'Atees',
    'sequence': '10',
    'license': 'AGPL-3',
    'author': 'Atees',
    'maintainer': 'Atees',
    'website': '',
    'depends': ['base', 'hr', 'sale_management','contacts','account'],
    'data': [
        'security/ir.model.access.csv',
        'data/data.xml',
        'views/partner_inherit_view.xml',
        'views/hr_employee_inherit.xml',

        # 'report/service_report.xml',
        # 'report/service_report_templates.xml',
    ],
    # 'images': ['static/description/icon.png'],
    'installable': True,
    'application': False,
    'auto_install': False,

}
