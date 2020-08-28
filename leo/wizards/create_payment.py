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
    year = fields.Char(required=True)
    date_of_payment = fields.Date(required=True)
    type = fields.Selection(required=True, default='rent', selection=TYPES)
    balance_after_payments = fields.Float(default=0)

    from_month = fields.Selection(selection=MONTHS)
    from_year = fields.Char()

    to_month = fields.Selection(selection=MONTHS)
    to_year = fields.Char()

    def add_payment(self):
        tenants = self.env['leo.tenant'].browse(self.env.context.get('active_ids'))
        if tenants:
            for tenant in tenants:
                self.env['leo.payment'].create({
                    'amount': self.amount,
                    'month': self.month,
                    'year': self.year,
                    'date_of_payment': self.date_of_payment,
                    'type': self.type,
                    'balance_after_payments': self.balance_after_payments,
                    'from_month': self.from_month,
                    'from_year': self.from_year,
                    'to_month': self.to_month,
                    'to_year': self.to_year,
                    'tenant_id': tenant.id,
                })
            else:
                tenant_id = self.env.context.get('active_id')
                self.env['leo.payment'].create({
                    'amount': self.amount,
                    'month': self.month,
                    'year': self.year,
                    'date_of_payment': self.date_of_payment,
                    'type': self.type,
                    'balance_after_payments': self.balance_after_payments,
                    'from_month': self.from_month,
                    'from_year': self.from_year,
                    'to_month': self.to_month,
                    'to_year': self.to_year,
                    'tenant_id': tenant_id,
                })
        return True
