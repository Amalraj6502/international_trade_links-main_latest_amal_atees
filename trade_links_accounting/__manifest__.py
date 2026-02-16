{
    'name': 'Trade Link HR Accounting',
    'version': '17.0.0.0.0',
    'category': 'Tradelink Accounting',
    'summary': 'Atees',
    'sequence': '10',
    'license': 'AGPL-3',
    'author': 'Atees',
    'maintainer': 'Atees',
    'website': '',
    'depends': ['base', 'account', ],
    'data': [
        'views/account_move_view.xml',
        "reports/paper_format.xml",
        "reports/reports.xml",
        "reports/tax_invoice_report.xml",
    ],
    'installable': True,
    'application': True,
    'auto_install': False,

}
