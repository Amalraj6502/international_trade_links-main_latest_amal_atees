import calendar
from base64 import encodebytes
from datetime import datetime, date
from io import BytesIO

from odoo import fields, models, _
from odoo.exceptions import ValidationError, UserError

try:
    from odoo.tools.misc import xlsxwriter
except ImportError:
    import xlsxwriter


class TimesheetReportWizard(models.TransientModel):
    _name = 'timesheet.report.wizard'
    _description = 'Timesheet Report Wizard'

    month = fields.Selection([
        ('1', 'January'), ('2', 'February'), ('3', 'March'), ('4', 'April'),
        ('5', 'May'), ('6', 'June'), ('7', 'July'), ('8', 'August'),
        ('9', 'September'), ('10', 'October'), ('11', 'November'), ('12', 'December')
    ], string='Month', required=True, default=lambda self: str(fields.Date.today().month))

    year = fields.Selection(
        [(str(y), str(y)) for y in range(datetime.today().year - 5, datetime.today().year + 1)],
        string="Year", required=True
    )
    fileout = fields.Binary('File', readonly=True)
    fileout_filename = fields.Char('Filename', readonly=True)
    partner_id = fields.Many2one('res.partner', 'Supplier')

    def _export(self, report_type):
        return self._print_report(report_type)

    def action_generate_report(self):
        self.ensure_one()
        report_type = "qweb-pdf"
        return self._export(report_type)

    def _print_report(self, data):
        res = {}
        data = {
            'model': 'timesheet.report.wizard',
            'form': self.read()[0]
        }
        return self.env.ref('trade_link_timesheet.action_timesheet_report').with_context(
            landscape=True).report_action(self, data=data)

    def action_generate_excel(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_url',
            'url': '/timesheet_report/excel/%s/%s' % (self.month, int(self.year)),
            'target': 'self',
        }

    def print_report_excel(self):
        if not self.month or self.year:
            raise ValidationError(_('Please Select Month And Year.'))

        active_ids_tmp = self.env.context.get('active_ids')
        active_model = self.env.context.get('active_model')
        data = {
            'form': self.read()[0],
            'ids': active_ids_tmp,
            'context': {'active_model': active_model},
        }

        file_io = BytesIO()
        workbook = xlsxwriter.Workbook(file_io)

        self.generate_xlsx_report(workbook, data=data)

        workbook.close()
        fout = encodebytes(file_io.getvalue())

        report_name = 'Timesheet Report Excel'
        self.write({'fileout': fout, 'fileout_filename': report_name})
        file_io.close()

        return {
            'type': 'ir.actions.act_url',
            'target': 'new',
            'url': 'web/content/?model=' + self._name + '&id=' + str(
                self.id) + '&field=fileout&download=true&filename=' + report_name,
        }

    def generate_xlsx_report(self, workbook, data=None, objs=None):
        sheet = workbook.add_worksheet(
            "Timesheet Report " + str(self.month) + ' - ' + str(self.year))
        heading = workbook.add_format({'border': 2, 'bold': True, 'font_size': 10})
        align = workbook.add_format({'border': 1, 'font_size': 10})

        year = int(self.year)
        month = int(self.month)

        if year < 2000 or year > 2100:
            raise UserError("Please enter a valid year between 2000 and 2100")

        last_day = calendar.monthrange(year, month)[1]
        date_from = date(year, month, 1)
        date_to = date(year, month, last_day)

        timesheet_lines = self.env['account.analytic.line'].sudo().search([
            ('date', '>=', date_from),
            ('date', '<=', date_to), ('supplier_id', '=', self.partner_id.id),
            ('is_timesheet', '=', True)
        ])

        if not timesheet_lines:
            raise UserError("No timesheet entries found for the selected period")

        partners = {}
        for line in timesheet_lines:
            partner_id = line.partner_id.id
            if partner_id not in partners:
                partners[partner_id] = {
                    'name': line.partner_id.name,
                    'code': line.partner_id.badge_id or '',
                    'category': line.partner_id.function or 'HELPER',
                    'days': {d: 0 for d in range(1, last_day + 1)},
                    'total_hours': 0.0,
                    'rate': line.rate or 0.00,
                    'cost': 0.0,
                }

            day = line.date.day
            partners[partner_id]['days'][day] += line.unit_amount
            partners[partner_id]['total_hours'] += line.unit_amount

        total_hours = sum(p['total_hours'] for p in partners.values())
        for partner in partners.values():
            partner['cost'] = partner['total_hours'] * partner['rate']
        total_cost = sum(p['cost'] for p in partners.values())

        style_specifications_white_center = workbook.add_format()
        style_specifications_white_center.set_fg_color('#f0f0f0')
        style_specifications_white_center.set_font_name('Times New Roman')
        style_specifications_white_center.set_bold()
        style_specifications_white_center.set_text_wrap()
        style_specifications_white_center.set_align('center')
        style_specifications_white_center.set_font_color('black')

        style_specification_data_blue = workbook.add_format()
        style_specification_data_blue.set_fg_color('#f0f0f0')
        style_specification_data_blue.set_font_name('Times New Roman')
        style_specification_data_blue.set_bold()
        style_specification_data_blue.set_text_wrap()
        style_specification_data_blue.set_align('left')
        style_specification_data_blue.set_border()

        style_specification_data_white = workbook.add_format()
        style_specification_data_white.set_fg_color('white')
        style_specification_data_white.set_font_name('Times New Roman')
        style_specification_data_white.set_bold()
        style_specification_data_white.set_text_wrap()
        style_specification_data_white.set_align('left')
        style_specification_data_white.set_border()

        format2_date = workbook.add_format(
            {'font_size': 12, 'align': 'vcenter', 'bold': False, 'bg_color': '#edf4f7', 'color': 'black',
             'num_format': 'dd/mm/yyyy'})

        sheet.set_column(0, 0, 10)
        sheet.set_column(1, 1, 10)
        sheet.set_column(2, 2, 10)
        sheet.set_column(3, 3, 10)
        sheet.set_column(4, 4, 10)
        sheet.set_column(5, 5, 10)
        sheet.set_column(6, 6, 10)
        sheet.set_column(7, 7, 10)
        sheet.set_column(8, 8, 10)
        sheet.set_column(9, 9, 10)
        sheet.set_column(10, 10, 10)
        sheet.set_column(11, 11, 10)
        sheet.set_column(12, 12, 10)
        sheet.set_column(13, 13, 10)
        sheet.set_column(14, 14, 10)

        row = 0
        col = 0
        sheet.merge_range(row, col, row, col + 14,
                          "Timesheet Report " + str(self.month) + ' - ' + str(self.year),
                          style_specifications_white_center)

        header_row = row + 1
        header_col = col
        sheet.write(header_row, header_col, 'SL No', style_specification_data_blue)
        sheet.write(header_row, header_col + 1, 'EMP CODE', style_specification_data_blue)
        sheet.write(header_row, header_col + 2, 'NAME', style_specification_data_blue)
        sheet.write(header_row, header_col + 3, 'CATEGORY', style_specification_data_blue)

        sheet.write(header_row, header_col + 4, '', style_specification_data_blue)

        next_number = 5
        for day in list(range(1, last_day + 1)):
            sheet.write(header_row, header_col + next_number, day, style_specification_data_blue)
            next_number += 1
        next_number + 1
        sheet.write(header_row, header_col + 6, 'TOTAL HOURS', style_specification_data_blue)
        sheet.write(header_row, header_col + 7, 'RATE/HR', style_specification_data_blue)
        sheet.write(header_row, header_col + 8, 'TOTAL COST', style_specification_data_blue)

        workorder_ids = self.env['mrp.workorder'].search(
            [('date_start', '>=', self.date_from), ('date_finished', '<=', self.date_to),
             ('state', '=', 'done')])
        row = 1
        if workorder_ids:
            for work in workorder_ids:
                raw_qty = sum(work.move_raw_ids.mapped('quantity'))
                anthracite_qty = sum(
                    work.move_raw_ids.filtered(lambda x: x.product_id.is_anthracite_coal).mapped('quantity'))
                soda_ash_qty = sum(work.move_raw_ids.filtered(lambda x: x.product_id.is_soda_ash).mapped('quantity'))
                fe_turning_qty = sum(
                    work.move_raw_ids.filtered(lambda x: x.product_id.is_fe_turning).mapped('quantity'))
                slag_qty = sum(
                    work.move_raw_ids.filtered(lambda x: x.product_id.is_slag).mapped('quantity'))
                total_qty = anthracite_qty + soda_ash_qty + fe_turning_qty
                row = row + 1
                col = col
                sheet.write(row, col, work.production_date, format2_date)
                sheet.write(row, col + 1, work.production_id.name, style_specification_data_white)
                sheet.write(row, col + 2, work.date_start, format2_date)
                sheet.write(row, col + 3, work.date_finished, format2_date)
                sheet.write(row, col + 4, work.duration, style_specification_data_white)
                sheet.write(row, col + 5,
                            work.workcenter_id.electricity_consumption if work.workcenter_id.electricity_consumption else '',
                            style_specification_data_white)
                sheet.write(row, col + 6, work.move_raw_ids.filtered(lambda x: x.picked)[0].product_id.categ_id.name,
                            style_specification_data_white)
                sheet.write(row, col + 7, raw_qty, style_specification_data_white)
                sheet.write(row, col + 8, anthracite_qty, style_specification_data_white)
                sheet.write(row, col + 9, soda_ash_qty, style_specification_data_white)
                sheet.write(row, col + 10, fe_turning_qty, style_specification_data_white)
                sheet.write(row, col + 11, total_qty, style_specification_data_white)
                sheet.write(row, col + 12, work.production_id.product_qty, style_specification_data_white)
                sheet.write(row, col + 13, (work.workcenter_id.recovery * 100), style_specification_data_white)
                sheet.write(row, col + 14, slag_qty, style_specification_data_white)
