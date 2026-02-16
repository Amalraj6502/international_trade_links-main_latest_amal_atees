from odoo import models, fields


class AccountAccount(models.Model):
    _inherit = 'account.account'

    active = fields.Boolean('Active', default=True, tracking=True)
