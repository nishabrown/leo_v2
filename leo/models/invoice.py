from odoo import models, fields, api


class Invoice(models.Model):
    _name = 'leo.invoice'
    _description = 'Invoice'
    _rec_name = 'number'
    _order = 'date desc'
    _inherit = ['mail.activity.mixin', 'mail.thread.cc']

    number = fields.Char(required=True)
    contact_id = fields.Many2one('res.partner', string='Contact', required=True)
    date = fields.Date(required=True)
    due_date = fields.Date()
    message = fields.Html()
    tax_percentage = fields.Float(default=lambda self: self.env.company.tax_percentage)
    particular_ids = fields.One2many('leo.invoice.particular', 'invoice_id', 'Particulars')
    amount_before_tax = fields.Float(store=True, readonly=True, compute='_get_totals')
    total_tax = fields.Float(store=True, readonly=True, compute='_get_totals')
    total = fields.Float(store=True, readonly=True, compute='_get_totals')

    @api.depends('particular_ids')
    def _get_totals(self):
        for record in self:
            amount_before_tax, total_tax, total = 0, 0, 0
            for particular in record.particular_ids:
                amount_before_tax += particular.amount
                total_tax += particular.amount * (record.tax_percentage / 100)
                total += particular.amount * (1 + (record.tax_percentage / 100))
            record.amount_before_tax = amount_before_tax
            record.total_tax = total_tax
            record.total = total


class Particular(models.Model):
    _name = 'leo.invoice.particular'
    _description = 'Invoice Particular'

    invoice_id = fields.Many2one('leo.invoice', string='Invoice')
    name = fields.Char(required=True, string='Description')
    quantity = fields.Float(required=True)
    unit_price = fields.Float(required=True)
    amount = fields.Float()

    @api.onchange('quantity', 'unit_price')
    def _onchange_tenant(self):
        if self.unit_price and self.quantity:
            total = self.quantity * self.unit_price
            self.amount = total * (1 + (self.invoice_id.tax_percentage / 100))
