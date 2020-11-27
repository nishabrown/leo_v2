from datetime import datetime

from odoo import models, fields, api, http


def daily_transactions(env, date, branch_id):
    return env['leo.daily_transactions'].search([('date', '=', date), ('branch_id.id', '=', branch_id)], limit=1)


class ContactBillTo(models.Model):
    _name = 'leo.contacts.billto'
    _description = 'Contacts Bill To'

    line = fields.Char(required=True)
    contact_id = fields.Many2one('res.partner', string='Contact')


class Contact(models.Model):
    _inherit = 'res.partner'

    bill_to_ids = fields.One2many('leo.contacts.billto', 'contact_id', 'Bill To')
    branch_id = fields.Many2one('leo.business.branch', 'Branch')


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
    particular_ids = fields.One2many('leo.invoice.particular', 'invoice_id', 'Particulars')
    payment_ids = fields.One2many('leo.invoice.payment', 'invoice_id', 'Payments')
    payments_count = fields.Integer(string='Payments', compute='_get_payments_count', store=True, )
    amount_before_tax = fields.Float(store=True, readonly=True, compute='_get_totals')
    total_tax = fields.Float(store=True, readonly=True, compute='_get_totals')
    total = fields.Float(store=True, readonly=True, compute='_get_totals')
    balance = fields.Float(store=True, readonly=True, compute='_get_payment_balance')
    paid = fields.Float(store=True, readonly=True, compute='_get_payment_balance')
    branch_id = fields.Many2one('leo.business.branch', related='contact_id.branch_id', store=True)

    @api.depends('payment_ids')
    def _get_payments_count(self):
        for record in self:
            record.payments_count = len(record.payment_ids)

    def open_invoice_payments(self):
        return {
            'name': "Invoice Payments",
            'view_mode': 'tree,form',
            'res_model': 'leo.invoice.payment',
            'view_id': False,
            'type': 'ir.actions.act_window',
            'domain': [('invoice_id', '=', self.id)],
        }

    def preview_invoice(self):
        return {
            "type": "ir.actions.act_url",
            "url": "/preview-invoice/{}".format(self.id),
            "target": "self",
        }

    def print_invoice(self):
        data = {
            'model': 'leo.invoice'
        }
        return self.env.ref('leo.invoice_pdf_report').with_context(landscape=True).report_action(self, data=data)

    @api.depends('particular_ids')
    def _get_totals(self):
        for record in self:
            amount_before_tax, total_tax, total = 0, 0, 0
            for particular in record.particular_ids:
                amount_before_tax += particular.amount
                total_tax += particular.tax_amount
                total += particular.final_amount
            record.amount_before_tax = amount_before_tax
            record.total_tax = total_tax
            record.total = total

    @api.depends('payment_ids')
    def _get_payment_balance(self):
        for record in self:
            total_paid = 0
            for payment in record.payment_ids:
                total_paid += payment.amount
            record.paid = total_paid
            record.balance = record.total - total_paid


class Particular(models.Model):
    _name = 'leo.invoice.particular'
    _description = 'Invoice Particular'

    invoice_id = fields.Many2one('leo.invoice', string='Invoice')
    name = fields.Char(required=True, string='Description')
    amount = fields.Float(required=True)
    final_amount = fields.Float(required=True, string='Total')
    tax_amount = fields.Float(readonly=True)
    tax_percentage = fields.Float()

    @api.onchange('amount', 'tax_percentage')
    def _onchange_tenant(self):
        self.tax_amount = self.amount * (self.tax_percentage / 100)
        self.final_amount = self.amount * (1 + (self.tax_percentage / 100))


class InvoicePayment(models.Model):
    _name = 'leo.invoice.payment'
    _description = 'Invoice Payment'
    _order = "date desc"
    _inherit = ['mail.activity.mixin', 'mail.thread.cc']

    invoice_id = fields.Many2one('leo.invoice', 'Invoice', required=True)
    contact_id = fields.Many2one('res.partner', 'Contact', required=True)
    amount = fields.Float(required=True, help="Amount paid")
    date = fields.Date(required=True, string='Date of Payment')
    invoice_total = fields.Float(related='invoice_id.total', readonly=True, string='Invoice Total')
    balance = fields.Float(readonly=True, store=True, compute='_get_balance')
    show_invoice = fields.Boolean(default=False)
    branch_id = fields.Many2one('leo.business.branch', related='contact_id.branch_id', store=True)

    def name_get(self):
        res = []
        for field in self:
            res.append((field.id, 'Invoice No.%s payment' % (
                field.invoice_id.number)))
        return res

    @api.model
    def create(self, vals_list):
        res = super(InvoicePayment, self).create(vals_list=vals_list)
        daily_record = daily_transactions(self.env, res.date, res.branch_id.id if res.branch_id else None)
        if daily_record:
            daily_record.payments += res.amount
            daily_record.gross_profit = daily_record.payments - daily_record.expenses
        else:
            self.env['leo.daily_transactions'].create({
                'date': res.date,
                'payments': res.amount,
                'gross_profit': res.amount,
                'branch_id': res.branch_id.id if res.branch_id else None
            })
        return res

    def write(self, vals):
        daily_record = daily_transactions(self.env, self.date, self.branch_id.id if self.branch_id else None)
        if daily_record:
            daily_record.payments -= self.amount
            daily_record.gross_profit = daily_record.payments - daily_record.expenses
        res = super(InvoicePayment, self).write(vals)
        if daily_record:
            daily_record.payments += self.amount
            daily_record.gross_profit = daily_record.payments - daily_record.expenses
        else:
            self.env['leo.daily_transactions'].create({
                'date': self.date,
                'payments': self.amount,
                'gross_profit': self.amount,
                'branch_id': self.branch_id.id if self.branch_id else None
            })
        return res

    def unlink(self):
        for record in self:
            daily_record = daily_transactions(self.env, record.date, record.branch_id.id if record.branch_id else None)
            if daily_record:
                daily_record.payments -= record.amount
                daily_record.gross_profit = daily_record.payments - daily_record.expenses
        res = super(InvoicePayment, self).unlink()
        return res

    @api.onchange('invoice_id')
    def _onchange_invoice_id(self):
        if not self.contact_id and self.invoice_id:
            self.invoice_id = None
            return {
                'warning': {'title': "Warning", 'message': "You need to select the contact first!",
                            'type': 'notification'},
            }
        self.amount = self.invoice_id.balance

    @api.onchange('contact_id')
    def _onchange_contact_id(self):
        if self.contact_id:
            self.invoice_id = None
            return {'domain': {'invoice_id': [('contact_id', '=', self.contact_id.id)]}}

    @api.depends('invoice_id', 'amount')
    def _get_balance(self):
        for record in self:
            record.balance = record.invoice_total - record.amount
