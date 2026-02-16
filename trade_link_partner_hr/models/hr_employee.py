from datetime import timedelta

from odoo import models, fields, api


class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    attachment = fields.One2many('hr.attachments', "hr_employee", string="Attachment")


class EmployeeAttachments(models.Model):
    _name = 'hr.attachments'
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _description = 'Attach Documents Related to the Employee'

    document_name = fields.Char()
    expiry = fields.Date()
    doc_attachment_partner = fields.Many2many('ir.attachment', 'attachment_ir_hr', 'doc_id1', 'attach_id1',
                                              string=" Attachment",
                                              help='You can attach documents', copy=False, required=True)
    hr_employee = fields.Many2one('hr.employee')
    product_id = fields.Many2one('product.template', string='Product')
    override_doc = fields.Boolean('Override', default=False, tracking=True,
                                  help="If set yes, creates partner even if attachments are not added")

    @api.model
    def cron_check_attachment_expiry(self):
        today = fields.Date.today()
        tomorrow = today + timedelta(days=1)

        expiring_attachments = self.search([('expiry', '=', tomorrow)])
        if expiring_attachments:
            for attachment in expiring_attachments:
                if attachment.hr_employee.work_email:
                    # template_id = self.env.ref('your_module_name.email_template_attachment_expiry')
                    self.env['mail.mail'].create({
                        'subject': 'Document Expiry Reminder',
                        'body_html': f'<p>Hi {attachment.hr_employee.name},</p>'
                                     f'<p>Your document <b>{attachment.document_name}</b> is going to expire on {attachment.expiry}.</p>',
                        'email_to': attachment.hr_employee.work_email,
                    }).send()