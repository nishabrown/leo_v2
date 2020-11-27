# -*- coding: utf-8 -*-
from odoo import http


class LeoController(http.Controller):
    @http.route('/preview-invoice/<invoice_id>', auth='user')
    def preview_invoice(self, invoice_id, **kw):
        return http.request.render('leo.invoice_pdf')
