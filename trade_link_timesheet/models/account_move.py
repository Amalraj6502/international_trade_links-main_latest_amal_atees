from num2words import num2words

from odoo import models, fields, api


class AccountMoveLine(models.Model):
    _inherit = 'account.move.line'

    batch_no = fields.Char('Batch No')
    po_number = fields.Char('PO Number')


class AccountMove(models.Model):
    _inherit = 'account.move'

    project_no = fields.Char('Project Name')
    amount_in_words_ar = fields.Char(string="Amount in Arabic Words", compute="_compute_amount_in_words_ar")
    tax_amount_in_words_ar = fields.Char(string="Tax Amount in Arabic Words", compute="_compute_amount_in_words_ar")
    tax_amount_in_words = fields.Char(required=False, compute="_amount_in_word", store=True)


    @api.depends('amount_tax')
    def _amount_in_word(self):
        for rec in self:
            rec.tax_amount_in_words = str(rec.currency_id.amount_to_text(rec.amount_tax))


    @api.depends('amount_total')
    def _compute_amount_in_words_ar(self):
        for rec in self:
            try:
                amount = float(rec.amount_total)
                rec.amount_in_words_ar = num2words(
                    amount,
                    lang='ar',
                    to='currency',
                    currency='SAR'
                ) + " فقط لا غير"

            except (ValueError, TypeError, AttributeError) as e:
                rec.amount_in_words_ar = "تعذر تحويل المبلغ إلى كلمات"
            except Exception as e:
                rec.amount_in_words_ar = "خطأ في النظام"
            try:
                amount = float(rec.amount_tax)
                rec.tax_amount_in_words_ar = num2words(
                    amount,
                    lang='ar',
                    to='currency',
                    currency='SAR'
                ) + " فقط لا غير"

            except (ValueError, TypeError, AttributeError) as e:
                rec.tax_amount_in_words_ar = "تعذر تحويل المبلغ إلى كلمات"
            except Exception as e:
                rec.tax_amount_in_words_ar = "خطأ في النظام"

