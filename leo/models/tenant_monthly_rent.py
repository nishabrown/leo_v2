from datetime import datetime

from odoo import models, fields, api


class TenantMonthlyRent(models.Model):
    _name = 'leo.tenant.monthly.rent'
    _description = 'monthly rent'

    tenant_id = fields.Many2one('leo.tenant', required=True)
    month = fields.Integer()
    year = fields.Integer()
    amount = fields.Float(string='Amount', digits=(10, 2), required=True)

    @api.model
    def calculate_monthly_rent(self):
        tenants = self.env['leo.tenant'].search([('terminated_on', '=', None)])
        for tenant in tenants:
            print(tenant.name)
            month = datetime.today().month
            year = datetime.today().year
            amount = tenant.unit_id.rent_per_month

            self.create({
                'tenant_id': tenant.id,
                'month': month,
                'year': year,
                'amount': amount
            })
            rent_balance = tenant.rent_balance + amount
            tenant.write({
                'rent_balance': rent_balance
            })
