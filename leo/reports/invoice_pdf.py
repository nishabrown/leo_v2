from odoo import models, fields, api, exceptions


class InvoicePdf(models.AbstractModel):
    _name = 'report.leo.invoice_pdf'
    _description = "invoice pdf"

    @api.model
    def _get_report_values(self, docids, data=None):
        report_obj = self.env['ir.actions.report']
        report = report_obj._get_report_from_name('leo.invoice_pdf')
        docargs = {
            'doc_ids': docids,
            'doc_model': report.model,
            'docs': self,
        }
        return docargs
