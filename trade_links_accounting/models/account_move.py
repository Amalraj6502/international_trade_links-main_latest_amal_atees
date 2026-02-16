from odoo import models, fields, api


class AccountMoveLine(models.Model):
    _inherit = 'account.move.line'

    tax_amount = fields.Monetary(string="Tax Amount", compute="_compute_tax_amount", store=True)

    @api.depends('price_unit', 'quantity', 'tax_ids', 'move_id.currency_id')
    @api.onchange('price_unit', 'quantity', 'tax_ids', 'move_id.currency_id')
    def _compute_tax_amount(self):
        for line in self:
            if line.tax_ids:
                taxes = line.tax_ids.compute_all(
                    line.price_unit,
                    currency=line.move_id.currency_id,
                    quantity=line.quantity,
                    product=line.product_id,
                    partner=line.move_id.partner_id,
                )
                line.tax_amount = sum(t.get('amount', 0.0) for t in taxes.get('taxes', []))
            else:
                line.tax_amount = 0.0