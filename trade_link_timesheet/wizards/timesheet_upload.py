import base64
import binascii
import calendar
import tempfile
import logging
from datetime import datetime, date

import xlrd
from openpyxl import load_workbook
from odoo import models, fields, _, api
from odoo.exceptions import UserError


_logger = logging.getLogger(__name__)


class ImportFile(models.TransientModel):
    _name = 'import.file'
    _description = 'Import File'

    xls_file = fields.Binary(string='Excel File')
    timesheet_id = fields.Many2one('account.analytic.line')
    month = fields.Selection(
        [(str(i), datetime(2000, i, 1).strftime('%B')) for i in range(1, 13)],
        string="Month", required=True
    )
    year = fields.Selection(
        [(str(y), str(y)) for y in range(datetime.today().year - 5, datetime.today().year + 1)],
        string="Year", required=True
    )
    partner_id = fields.Many2one('res.partner', 'Client')
    is_need_invoice = fields.Boolean('Invoice Required?',
                                     help='Enable this to create invoice with the total value hrs of the attached timesheet lines')

    @api.onchange('is_need_invoice')
    def onchange_is_need_invoice(self):
        """ Warn if the user enables the invoice generation option """
        if self.is_need_invoice:
            return {
                'warning': {
                    'title': _('Warning'),
                    'message': _("You have enabled the invoice creation option. "
                                 "This will create an invoice based on the total hours imported.")
                }
            }

    def action_download_xls(self):
        self.ensure_one()
        filename = 'sample_excel.xlsx'
        return {
            'type': 'ir.actions.act_url',
            'url': f'/download/xls/{filename}',
            'target': 'self',
        }

    # def import_order_lines(self):
    #     try:
    #         file_string = tempfile.NamedTemporaryFile(suffix=".xlsx")
    #         file_string.write(binascii.a2b_base64(self.xls_file))
    #         file_string.seek(0)  # Ensure file is read from the beginning
    #         book = xlrd.open_workbook(file_string.name)
    #     except Exception as e:
    #         raise UserError(_("Error loading file: %s") % str(e))
    #
    #     timesheet_model = self.env["account.analytic.line"]
    #     line_vals = []
    #
    #     for sheet in book.sheets():
    #         for row in range(1, sheet.nrows):  # Skip header row
    #             row_values = sheet.row_values(row)
    #             print(row_values[1])
    #             # date = row_values[0]  # Date
    #
    #             badge_no = str(row_values[1])  # Employee ID
    #             name = row_values[2]  # Employee Name
    #             department = row_values[3]  # Department
    #             rate = float(row_values[4])  # Hourly rate
    #             print(badge_no, ">>>>", name, ">>>>>>", department, rate)
    #
    #             # Loop through each day (columns 5 to 35 assuming 31 days)
    #             print(len(row_values))
    #             for day in range(5, min(len(row_values), 36)):
    #                 print(day)
    #                 hours = float(row_values[day]) if row_values[day] else 0.0
    #                 print(hours, "hoursss")
    #                 if hours > 0:
    #                     try:
    #                         day_value = int(sheet.cell_value(0, day))
    #                         day_date = date(int(self.year), int(self.month), day_value)
    #                     except Exception as e:
    #                         raise UserError(f"Invalid date constructed: {e}")
    #
    #                     line_vals.append({
    #                         "name": f"Timesheet for {name} on {day_date}",
    #                         "date": day_date,
    #                         "unit_amount": hours,
    #                         "barcode": badge_no,
    #                         "employee_id": self._get_worker_id(badge_no),
    #                         "partner_id": self.partner_id.id
    #                     })
    #
    #     if line_vals:
    #         timesheet_id = timesheet_model.create(line_vals)
    #         print(timesheet_id, "timeee")
    #         timesheet_id.onchange_partner_id()
    #     return {
    #         'type': 'ir.actions.client',
    #         'tag': 'reload',
    #     }

    # def import_order_lines(self):
    #     try:
    #         temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx")
    #         _logger.info("Temporary file created: %s", temp_file.name)
    #
    #         # Decode and write the uploaded file content
    #         temp_file.write(base64.b64decode(self.xls_file))
    #         temp_file.seek(0)
    #         temp_file.close()
    #
    #         # Use openpyxl to read the xlsx file
    #         workbook = load_workbook(filename=temp_file.name, data_only=True)
    #         sheet = workbook.active
    #
    #         _logger.info("Workbook loaded successfully: %s", sheet.title)
    #
    #         # Example: Reading rows
    #         for row in sheet.iter_rows(min_row=2, values_only=True):
    #             _logger.info("Row data: %s", row)
    #
    #     except Exception as e:
    #         raise UserError(_("Error loading file: %s") % str(e))
    #
    #     expected_headers = ['No', 'BADGE NO', 'Name', 'Category', 'Rate']
    #     timesheet_model = self.env['account.analytic.line']
    #     invoice_model = self.env['account.move']
    #     line_vals = []
    #     invoice_group = {}
    #
    #     selected_year = int(self.year)
    #     selected_month = int(self.month)
    #     days_in_selected_month = calendar.monthrange(selected_year, selected_month)[1]
    #
    #     for sheet in book.sheets():
    #         header_row = sheet.row_values(0)
    #         actual_days = 0
    #
    #         for i, expected in enumerate(expected_headers):
    #             if header_row[i].strip() != expected:
    #                 raise UserError(_(
    #                     "Header mismatch at column {}: Expected '{}', found '{}'. Please correct and upload again."
    #                 ).format(i + 1, expected, header_row[i]))
    #
    #         for day in header_row[5:]:
    #             if isinstance(day, float) or isinstance(day, int):
    #                 actual_days += 1
    #
    #         if actual_days > days_in_selected_month:
    #             raise UserError(_(
    #                 "The uploaded Excel contains %d day-columns, but selected month '%s' only has %d days."
    #             ) % (actual_days, datetime(2000, selected_month, 1).strftime('%B'), days_in_selected_month))
    #
    #         for row in range(1, sheet.nrows):
    #             row_values = sheet.row_values(row)
    #
    #             badge_no = str(row_values[1])
    #             name = row_values[2]
    #             department = row_values[3]
    #             rate = float(row_values[4])
    #
    #             for day_index in range(5, min(len(row_values), 5 + days_in_selected_month)):
    #                 hours = float(row_values[day_index]) if row_values[day_index] else 0.0
    #                 if hours > 0:
    #                     day_number = int(sheet.cell_value(0, day_index))
    #                     try:
    #                         day_date = date(selected_year, selected_month, day_number)
    #                     except Exception as e:
    #                         raise UserError(f"Invalid date {day_number}-{selected_month}-{selected_year}: {e}")
    #
    #                     worker_id = self._get_worker_id(badge_no)
    #
    #                     line_data = {
    #                         'name': f'Timesheet: {name} - {day_date}',
    #                         'date': day_date,
    #                         'unit_amount': hours,
    #                         'barcode': badge_no,
    #                         'employee_id': self.env.user.employee_id.id,
    #                         'partner_id': worker_id,
    #                         'amount': rate * hours,
    #                     }
    #                     line_vals.append(line_data)
    #
    #                     if self.is_need_invoice and self.partner_id:
    #                         company_partner = self.partner_id.parent_id or self.partner_id
    #                         invoice_group.setdefault(company_partner.id, {
    #                             'partner': company_partner,
    #                             'total': 0.0,
    #                             'lines': []
    #                         })
    #                         invoice_group[company_partner.id]['total'] += rate * hours
    #                         invoice_group[company_partner.id]['lines'].append(line_data)
    #
    #     if line_vals:
    #         timesheet_model.create(line_vals)
    #
    #     if self.is_need_invoice:
    #         for partner_data in invoice_group.values():
    #             invoice_model.create({
    #                 'move_type': 'out_invoice',
    #                 'partner_id': partner_data['partner'].id,
    #                 'invoice_date': fields.Date.today(),
    #                 'invoice_line_ids': [(0, 0, {
    #                     'name': 'Timesheet Invoice',
    #                     'quantity': 1,
    #                     'price_unit': partner_data['total'],
    #                 })]
    #             })
    #
    #     return {'type': 'ir.actions.client', 'tag': 'reload'}




    def import_order_lines(self):
        if not self.xls_file:
            raise UserError(_("No file uploaded."))

            # Decode file if it's base64 encoded (Odoo Binary field typically is)
        decoded_file = base64.b64decode(self.xls_file)
        _logger.info("deeeeeeeee %s", decoded_file)

        # Write to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx") as temp_file:
            temp_file.write(decoded_file)
            temp_file_path = temp_file.name
        _logger.info("TEEEEEEE %s", temp_file_path)

        # Load the Excel workbook using openpyxl
        workbook = load_workbook(filename=temp_file_path, data_only=True)
        _logger.info("Workbooksssssss %s", workbook)

        sheet = workbook.active
        _logger.info("Workbook loaded successfully: %s", sheet.title)
        expected_headers = ['No', 'BADGE NO', 'Name', 'Category', 'Rate']
        timesheet_model = self.env['account.analytic.line']
        invoice_model = self.env['account.move']
        line_vals = []
        invoice_group = {}

        selected_year = int(self.year)
        selected_month = int(self.month)
        days_in_selected_month = calendar.monthrange(selected_year, selected_month)[1]

        # Read the header row
        header_row = [cell.value for cell in next(sheet.iter_rows(min_row=1, max_row=1))]

        # Validate headers
        for i, expected in enumerate(expected_headers):
            actual = str(header_row[i]).strip() if header_row[i] else ""
            if actual != expected:
                raise UserError(_(
                    "Header mismatch at column {}: Expected '{}', found '{}'. Please correct and upload again."
                ).format(i + 1, expected, actual))

        actual_days = 0
        for cell in header_row[5:]:
            if isinstance(cell, (int, float)):
                actual_days += 1

        if actual_days > days_in_selected_month:
            raise UserError(_(
                "The uploaded Excel contains %d day-columns, but selected month '%s' only has %d days."
            ) % (actual_days, datetime(2000, selected_month, 1).strftime('%B'), days_in_selected_month))

        for row in sheet.iter_rows(min_row=2, values_only=True):
            badge_no = str(row[1]) if row[1] else ''
            name = row[2]
            department = row[3]
            rate = float(row[4]) if row[4] else 0.0

            for day_index in range(5, min(len(row), 5 + days_in_selected_month)):
                hours = float(row[day_index]) if row[day_index] else 0.0
                if hours > 0:
                    print(day_index)
                    day_number = int(header_row[day_index])
                    try:
                        day_date = date(selected_year, selected_month, day_number)
                    except Exception as e:
                        raise UserError(f"Invalid date {day_number}-{selected_month}-{selected_year}: {e}")

                    worker_id = self._get_worker_id(badge_no)

                    line_data = {
                        'name': f'Timesheet: {name} - {day_date}',
                        'date': day_date,
                        'unit_amount': hours,
                        'barcode': badge_no,
                        'employee_id': self.env.user.employee_id.id,
                        'partner_id': worker_id,
                        'amount': rate * hours,
                        'is_timesheet' : True,
                        'rate': rate,
                        'client_id': self.partner_id.id
                    }
                    line_vals.append(line_data)

                    if self.is_need_invoice and self.partner_id:
                        company_partner = self.partner_id.parent_id or self.partner_id
                        invoice_group.setdefault(company_partner.id, {
                            'partner': company_partner,
                            'total': 0.0,
                            'lines': []
                        })
                        invoice_group[company_partner.id]['total'] += rate * hours
                        invoice_group[company_partner.id]['lines'].append(line_data)

        if line_vals:
            timesheet_id = timesheet_model.create(line_vals)
            timesheet_id.onchange_partner_id()

        if self.is_need_invoice:
            for partner_data in invoice_group.values():
                invoice_model.create({
                    'move_type': 'out_invoice',
                    'partner_id': partner_data['partner'].id,
                    'invoice_date': fields.Date.today(),
                    'invoice_line_ids': [(0, 0, {
                        'name': 'Timesheet Invoice',
                        'quantity': 1,
                        'price_unit': partner_data['total'],
                    })]
                })

        return {'type': 'ir.actions.client', 'tag': 'reload'}

    def _get_worker_id(self, badge_no):
        """Fetch Employee ID based on badge number"""
        worker = self.env["res.partner"].search([("badge_id", "=", badge_no)], limit=1)
        if not worker:
            raise UserError(_("Worker with badge number %s not found") % badge_no)
        return worker.id

    def _get_analytic_account(self, internal_ref):
        """Fetch Analytic Account based on internal reference"""
        account = self.env["account.analytic.account"].search([("code", "=", internal_ref)], limit=1)
        if not account:
            raise UserError(_("Analytic account with reference %s not found") % internal_ref)
        return account.id
