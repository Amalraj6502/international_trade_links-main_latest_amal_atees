import calendar
import os
from odoo import http
from odoo.exceptions import UserError
from odoo.http import request
import xlsxwriter
import io
from datetime import datetime, date


class FileDownloadController(http.Controller):

    @http.route('/download/xls/<string:filename>', type='http', auth="public", website=True)
    def download_xls(self, filename, **kwargs):
        module_path = os.path.dirname(os.path.abspath(__file__))
        file_path = os.path.join(module_path, '../static/src/xls', filename)

        if not os.path.exists(file_path):
            return request.not_found()

        with open(file_path, 'rb') as file:
            file_content = file.read()

        return request.make_response(file_content, headers=[
            ('Content-Type', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'),
            ('Content-Disposition', f'attachment; filename={filename}')
        ])