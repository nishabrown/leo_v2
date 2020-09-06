import uuid
import calendar

from odoo import models, fields, api
from .tenant import MONTHS

TYPES = [
    ('rent', 'Rent'),
    ('deposit', 'Deposit'),
    ('fine', 'Fine'),
    ('lease_agreement_fee', 'Lease Agreement Fee'),
]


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

    # @api.model
    # def create(self, vals_list):
    #     if not vals_list.get('migration', False):
    #         vals_list['name'] = uuid.uuid4().hex[:10].upper()
    #         month_name = calendar.month_name[int(vals_list.get('month'))]
    #         vals_list['month_name'] = month_name
    #         vals_list['time'] = "{} {}".format(month_name, vals_list.get('year'))
    #         payment = super(Payment, self).create(vals_list)
    #         # Calculate commission
    #         commission = self.calculate_commission(payment.tenant_id.id, payment.amount)
    #         self.record_monthly_income(payment.tenant_id.building_id.id, payment.year, payment.month, commission)
    #         if payment.type == 'rent':
    #             payment.tenant_id.rent_balance = payment.tenant_id.rent_balance - payment.amount
    #         return payment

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
        print(income, 'income')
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
