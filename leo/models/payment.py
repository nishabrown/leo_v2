from odoo import models, fields
from .tenant import MONTHS

TYPES = [
    ('rent', 'Rent'),
    ('deposit', 'Deposit'),
    ('fine', 'Fine'),
    ('lease_agreement_fee', 'Lease Agreement Fee'),
]


class Payment(models.Model):
    _name = 'leo.payment'
    _description = 'tenant payment record'

    name = fields.Float(string='Amount', digits=(10, 2), required=True)
    number = fields.Char()
    month = fields.Selection(selection=MONTHS)
    month_name = fields.Char()
    year = fields.Char()
    date_of_payment = fields.Date(required=True)
    type = fields.Selection(required=True, default='rent', selection=TYPES)
    balance_after_payments = fields.Float(default=0)

    from_month = fields.Selection(selection=MONTHS)
    from_month_name = fields.Char()
    from_year = fields.Char()

    to_month = fields.Selection(selection=MONTHS)
    to_month_name = fields.Char()
    to_year = fields.Char()

    tenant_id = fields.Many2one('leo.tenant', required=True)
    commercial = fields.Boolean(default=False, related="tenant_id.commercial")
