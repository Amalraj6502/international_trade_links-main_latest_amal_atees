from odoo import models, fields, api


class ResCompany(models.Model):
    _inherit = 'res.company'

    name_in_arabic = fields.Text('Name in Arabic')