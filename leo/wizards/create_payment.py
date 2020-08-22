import uuid
import calendar

from odoo import models, fields, api
from ..models.tenant import MONTHS

TYPES = [
    ('rent', 'Rent'),
    ('deposit', 'Deposit'),
    ('fine', 'Fine'),
    ('lease_agreement_fee', 'Lease Agreement Fee'),
]


class Payment(models.TransientModel):
    _name = 'leo.payment.wizard'
    _description = 'tenant payment record wizard'

    amount = fields.Float(string='Amount', digits=(10, 2), required=True)
    month = fields.Selection(selection=MONTHS, required=True)
    year = fields.Char()
    date_of_payment = fields.Date(required=True)
    type = fields.Selection(required=True, default='rent', selection=TYPES)
    balance_after_payments = fields.Float(default=0)

    from_month = fields.Selection(selection=MONTHS)
    from_year = fields.Char()

    to_month = fields.Selection(selection=MONTHS)
    to_year = fields.Char()

    tenant_id = fields.Many2one('leo.tenant', required=True)
    commercial = fields.Boolean(default=False, related="tenant_id.commercial")

    def add_payment(self):
        self.env['leo.payment'].create({
            'amount': self.amount,
            'month': self.month,
            'year': self.year,
            'date_of_payment': self.date_of_payment,
            'type': self.type,
            'balance_after_payments': self.balance_after_payments,
            'from_month': self.from_month,
            'from_year': self.from_year,
            'commercial': self.commercial,
            'to_month': self.to_month,
            'to_year': self.to_year,
            'tenant_id': self.tenant_id.id,
        })
        return True
