from odoo import api, fields, models


class UpdateRentDue(models.TransientModel):
    _name = 'leo.rent.due.wizard'
    _description = 'rent due'

    rent_due = fields.Float(string='Rent Due', digits=(10, 2), required=True)

    def update_rent_due(self):
        print('rent due', self.rent_due)
        tenants = self.env['leo.tenant'].browse(self.env.context.get('active_ids'))
        if tenants:
            for tenant in tenants:
                print(tenant.rent_balance, 'balance')
                tenant.rent_balance = self.rent_due
            else:
                tenant = self.env['leo.tenant'].browse(self.env.context.get('active_id'))
                tenant.rent_balance = self.rent_due
        return True
