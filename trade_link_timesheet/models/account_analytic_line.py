from odoo import models, fields, api


class HRTimesheet(models.Model):
    _inherit = 'account.analytic.line'
    _order = 'supplier_id desc'

    rate = fields.Monetary('Rate')
    # category_id = fields.Many2one('Rate')
    barcode = fields.Char('Badge ID')
    department_id = fields.Many2one('hr.department', 'Department')
    supplier_id = fields.Many2one('res.partner', 'Supplier')
    is_timesheet = fields.Boolean('Is TimeSheet')
    client_id = fields.Many2one('res.partner','Client')

    @api.onchange('partner_id')
    def onchange_partner_id(self):
        for i in self:
            if i.partner_id:
                i.supplier_id = i.partner_id.parent_id.id
                i.rate = i.partner_id.per_hr_cost

    @api.onchange('barcode')
    @api.depends('barcode')
    def onchange_barcode(self):
        for i in self:
            if i.barcode:
                employee_id = self.env['hr.employee'].search([('barcode', '=', i.barcode)], limit=1)
                if employee_id:
                    i.employee_id = employee_id.id
