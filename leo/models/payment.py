import calendar
import json
import uuid

import requests

from odoo import models, fields, api
from .tenant import MONTHS

TYPES = [
    ('rent', 'Rent'),
    ('deposit', 'Deposit'),
    ('fine', 'Fine'),
    ('lease_agreement_fee', 'Lease Agreement Fee'),
]
API_URL = 'http://127.0.0.1:8000'


class Payment(models.Model):
    _name = 'leo.payment'
    _description = 'payments'
    _order = "create_date desc"
    _inherit = ['mail.activity.mixin', 'mail.thread.cc']

    name = fields.Char(required=True, string="Number")
    amount = fields.Float(string='Amount', digits=(10, 2), required=True)
    month = fields.Selection(selection=MONTHS, required=True)
    month_name = fields.Char(string='Month')
    year = fields.Char(required=True)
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

    time = fields.Char(string="Month", help="This is month name + year")
    period = fields.Char(string="Period")
    branch_id = fields.Many2one('leo.business.branch', related='tenant_id.branch_id', store=True)

    def name_get(self):
        res = []
        for field in self:
            res.append((field.id, 'Receipt No. %s, (%s, %s %s)' % (
                field.name, field.tenant_id.name, field.month_name, field.year)))
        return res

    @api.onchange('tenant_id')
    def _onchange_tenant(self):
        tenant = self.tenant_id
        self.amount = tenant.rent_balance
        self.balance_after_payments = 0

    @api.onchange('amount')
    def _onchange_amount(self):
        self.balance_after_payments = float(self.tenant_id.rent_balance) - float(self.amount)

    @api.model
    def create(self, vals_list):
        if not vals_list.get('migration', False):
            vals_list['name'] = uuid.uuid4().hex[:10].upper()
            month_name = calendar.month_name[int(vals_list.get('month'))]
            vals_list['month_name'] = month_name
            vals_list['time'] = "{} {}".format(month_name, vals_list.get('year'))
            payment = super(Payment, self).create(vals_list)
            # Calculate commission
            commission = self.calculate_commission(payment.tenant_id.id, payment.amount)
            self.record_monthly_income(payment.tenant_id.building_id.id, payment.year, payment.month, commission)
            if payment.type == 'rent':
                payment.tenant_id.rent_balance = payment.tenant_id.rent_balance - payment.amount
            return payment

    def write(self, vals):
        if vals.get('month') or vals.get('year'):
            month_name = calendar.month_name[int(vals.get('month', self.month))]
            vals['month_name'] = month_name
            vals['time'] = "{} {}".format(month_name, vals.get('year', self.year))
        write_result = super(Payment, self).write(vals)
        return write_result

    def calculate_commission(self, tenant_id, amount):
        tenant = self.env['leo.tenant'].browse(tenant_id)
        building_commission = self.env['leo.building.commission']. \
            search([('building_id', '=', tenant.building_id.id), ('unit_type_id', '=', tenant.unit_id.unit_type_id.id)])
        if building_commission and building_commission.amount:
            return float(amount) * (float(building_commission.amount) / 100)
        return 0

    def record_monthly_income(self, building_id, year, month, commission, action='add'):

        income = self.env['leo.monthly.income'] \
            .search([('month', '=', month), ('year', '=', year), ('building_id', '=', building_id)], limit=1)
        if income.exists():
            if action == 'add':
                income.actual_commission = income.actual_commission + commission
            else:
                income.actual_commission = income.actual_commission - commission
        else:
            self.env['leo.monthly.income'].create([{
                'month': str(month),
                'year': year,
                'building_id': building_id,
                'actual_commission': commission,
            }])
        building = self.env['leo.building'].browse(building_id)
        if action == 'add':
            building.income_payment_balance = building.income_payment_balance + commission
        else:
            building.income_payment_balance = building.income_payment_balance - commission

    def prepare_receipts(self):
        payment_ids_to_print = []
        receipts = []
        for receipt in self:
            if receipt.id not in payment_ids_to_print:
                # find other payments by this tenant on this date
                payments = self.search(
                    [('tenant_id', '=', receipt.tenant_id.id), ('date_of_payment', '=', receipt.date_of_payment)])
                total = 0
                current_payments = []
                for payment in payments:
                    total += payment.amount
                    payment_ids_to_print.append(payment.id)
                    current_payments.append({
                        'number': payment.name,
                        'building_name': payment.tenant_id.building_id.name,
                        'date_of_payment': payment.date_of_payment.strftime('%d/%m/%Y'),
                        'tenant_name': payment.tenant_id.name,
                        'unit_name': payment.tenant_id.unit_id.name,
                        'from_month': "Period" if payment.from_month else "Month",
                        'type': payment.type,
                        'from_month_name': payment.from_month_name,
                        'from_year': payment.from_year,
                        'to_month_name': payment.to_month_name,
                        'to_year': payment.to_year,
                        'month_name': payment.month_name,
                        'year': payment.year,
                        'amount': payment.amount,
                        'balance_after_payments': payment.balance_after_payments,
                        'created_by': payment.create_uid.name
                    })
                receipts.append({
                    'total': total,
                    'payments': current_payments,
                    'tenant_name': current_payments[0]['tenant_name'],
                    'from_month_name': current_payments[0]['from_month_name'],
                    'from_year': current_payments[0]['from_year'],
                    'to_month_name': current_payments[0]['to_month_name'],
                    'to_year': current_payments[0]['to_year'],
                    'month_name': current_payments[0]['month_name'],
                    'year': current_payments[0]['year'],
                })
        return receipts

    def print_receipts_individually(self):
        receipts = self.prepare_receipts()
        response = requests.post('{}/api/print-individual-receipts'.format(API_URL), json=receipts)
        data = response.json()
        return {
            "type": "ir.actions.act_url",
            "url": "{}/api/download-receipts/{}".format(API_URL, data['uuid']),
            "target": "new",
        }

    def print_receipts(self):
        receipts = self.prepare_receipts()
        response = requests.post('{}/api/print-receipt'.format(API_URL), json=receipts)
        return {
            "type": "ir.actions.act_url",
            "url": "{}/api/download-receipt/{}".format(API_URL, response.json()),
            "target": "new",
        }
