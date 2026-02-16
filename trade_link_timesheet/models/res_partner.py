from odoo import models, fields, api


class ResPartner(models.Model):
    _inherit = 'res.partner'

    date_of_joining = fields.Date('Date of Joining')
    per_hr_cost = fields.Monetary('Per Hr Cost')
    badge_id = fields.Char('Badge ID')
    is_worker = fields.Boolean('Is Worker')
