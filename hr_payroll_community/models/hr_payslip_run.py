# -*- coding: utf-8 -*-

from datetime import date, datetime

from dateutil.relativedelta import relativedelta

from odoo import fields, models
from odoo.exceptions import ValidationError


class HrPayslipRun(models.Model):
    """Create new model for getting Payslip Batches"""
    _name = 'hr.payslip.run'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    _description = 'Payslip Batches'

    name = fields.Char(required=True, help="Name for Payslip Batches",
                       string="Name")
    slip_ids = fields.One2many('hr.payslip',
                               'payslip_run_id',
                               string='Payslips',
                               help="Choose Payslips for Batches")
    state = fields.Selection([
        ('draft', 'Draft'), ('confirm', 'Confirm'),
        ('hr_approve', 'HR Approve'), ('finance_approve', 'Finance Approve'), ('md_approve', 'MD Approve'),
        ('close', 'Close'), ('cancel', 'Cancel')
    ], string='Status', index=True, readonly=True, copy=False, default='draft',
        help="Status for Payslip Batches", tracking=True)
    date_start = fields.Date(string='Date From', required=True,
                             help="start date for batch",
                             default=lambda self: fields.Date.to_string(
                                 date.today().replace(day=1)))
    date_end = fields.Date(string='Date To', required=True,
                           help="End date for batch",
                           default=lambda self: fields.Date.to_string(
                               (datetime.now() + relativedelta(months=+1, day=1,
                                                               days=-1)).date())
                           )
    credit_note = fields.Boolean(string='Credit Note',
                                 help="If its checked, indicates that all"
                                      "payslips generated from here are refund"
                                      "payslips.")

    def action_payslip_run(self):
        """Function for state change"""
        return self.write({'state': 'draft'})

    def close_payslip_run(self):
        """Function for state change"""
        return self.write({'state': 'close'})

    # def action_confirm(self):
    #     self.state = 'confirm'
    #     for k in self.slip_ids:
    #         k.state = 'approval'
    #
    # def action_approve_hr(self):
    #     for i in self:
    #         if i.state == 'confirm':
    #             i.state = 'hr_approve'
    #
    # def action_approve_finance(self):
    #     if self.state == 'hr_approve':
    #         self.state = 'finance_approve'
    #
    # def action_approve_md(self):
    #     if self.state == 'finance_approve':
    #         self.state = 'md_approve'
    #         for k in self.slip_ids:
    #             k.action_payslip_done()

    def action_confirm(self):
        self.state = 'confirm'
        for k in self.slip_ids:
            k.state = 'approval'

        # Send notification to HR Manager
        hr_manager_group = self.env.ref('hr.group_hr_manager')
        hr_users = hr_manager_group.users
        if hr_users:
            self.activity_schedule(
                'hr_payroll_community.approve_hr_payroll',
                summary='Approval Request',
                note='A new request requires your HR approval.',
                user_id=hr_users[0].id  # Sends to first HR manager found
            )

    def action_approve_hr(self):
        for i in self:
            if i.state == 'confirm':
                i.state = 'hr_approve'
                # Mark HR activity as done
                self.activity_feedback(['hr_payroll_community.approve_hr_payroll'])

                # Send notification to Finance Accountant
                finance_group = self.env.ref('account.group_account_user')
                finance_users = finance_group.users
                if finance_users:
                    self.activity_schedule(
                        'hr_payroll_community.approve_finance_payroll',
                        summary='Finance Approval Request',
                        note='This request has been HR approved and requires your finance approval.',
                        user_id=finance_users[0].id  # Sends to first finance user found
                    )

    def action_approve_finance(self):
        if self.state == 'hr_approve':
            self.state = 'finance_approve'
            # Mark Finance activity as done
            self.activity_feedback(['hr_payroll_community.approve_finance_payroll'])

            # Send notification to MD
            md_group = self.env.ref('base.group_erp_manager')  # Typically MD has ERP Manager rights
            md_users = md_group.users
            if md_users:
                self.activity_schedule(
                    'hr_payroll_community.approve_md_payroll',
                    summary='MD Approval Request',
                    note='This request has been finance approved and requires your final approval.',
                    user_id=md_users[0].id  # Sends to first MD user found
                )

    def action_approve_md(self):
        if self.state == 'finance_approve':
            self.state = 'md_approve'
            self.activity_feedback(['hr_payroll_community.approve_md_payroll'])
            for k in self.slip_ids:
                k.action_payslip_done()

    def cancel(self):
        for i in self:
            for k in i.slip_ids:
                if k.state == 'done':
                    raise ValidationError('You cannot cancel confirmed Slips')
            i.state = 'cancel'
