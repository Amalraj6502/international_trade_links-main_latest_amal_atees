# -*- coding: utf-8 -*-

from odoo import fields, models


class SettlementReason(models.Model):
    _name = 'settlement.reason'
    _rec_name = 'settlement_reason'
    _description = 'Settlement Reason'

    settlement_reason = fields.Char(string="Reason", required=True,
                                    help="Reason for settlement")
    description = fields.Text(string="Description",
                              help="Description for settlement")
