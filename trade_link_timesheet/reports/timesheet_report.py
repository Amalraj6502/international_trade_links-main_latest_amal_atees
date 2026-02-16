import calendar
from datetime import datetime, date

from odoo import api, models, fields, _
from odoo.exceptions import UserError


class TimesheetReport(models.AbstractModel):
    _name = 'report.trade_link_timesheet.report_timesheet_template'
    _description = 'Trade Link Timesheet Report'

    @api.model
    def _get_report_values(self, docids, data=None):
        if not data or not data.get('form'):
            raise UserError(_("Missing data to generate report."))

        year = int(data['form'].get('year'))
        month = int(data['form'].get('month'))

        if year < 2000 or year > 2100:
            raise UserError("Please enter a valid year between 2000 and 2100")

        last_day = calendar.monthrange(year, month)[1]
        date_from = date(year, month, 1)
        date_to = date(year, month, last_day)
        # print(data)
        supplier_id = data['form'].get('partner_id')[0]
        supplier_name = data['form'].get('partner_id')[1]
        # print(supplier_id, "SUPP")
        timesheet_lines = self.env['account.analytic.line'].sudo().search([
            ('date', '>=', date_from),
            ('date', '<=', date_to), ('supplier_id', '=', supplier_id),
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
                    'category': line.partner_id.function or '',
                    'days': {d: 0 for d in range(1, last_day + 1)},
                    'total_hours': 0.0,
                    'rate': line.partner_id.per_hr_cost or 0.00,
                    'cost': sum(timesheet_lines.mapped('amount')),
                }

            day = line.date.day
            partners[partner_id]['days'][day] += line.unit_amount
            partners[partner_id]['total_hours'] += line.unit_amount

        total_hours = sum(p['total_hours'] for p in partners.values())
        for partner in partners.values():
            partner['cost'] = partner['total_hours'] * partner['rate']
        total_cost = sum(p['cost'] for p in partners.values())

        return {
            'month': datetime.strptime(str(month), "%m").strftime("%B"),
            'year': year,
            'date_from': date_from.strftime("%d/%m/%Y"),
            'date_to': date_to.strftime("%d/%m/%Y"),
            'days_in_month': list(range(1, last_day + 1)),
            'partners': partners,
            'total_hours': total_hours,
            'total_cost': total_cost,
            'supplier_id': supplier_name,
            'current_date': fields.Date.today().strftime("%d/%m/%Y"),
        }
