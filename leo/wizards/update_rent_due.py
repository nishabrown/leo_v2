from odoo import api, fields, models


class UpdateRentDue(models.TransientModel):
    _name = 'leo.rent.due.wizard'
    _description = 'rent due'

    rent_due = fields.Float(string='Rent Due', digits=(10, 2), required=True)

    def update_rent_due(self):
        tenants = self.env['leo.tenant'].browse(self.env.context.get('active_ids'))
        for tenant in tenants:
            if tenant.terminated_on:
                self.env.user.notify_danger(
                    title='Update Error',
                    message='This user has already been terminated'.format(tenant.name),
                    sticky=True)
                return False
            tenant.rent_balance = self.rent_due
        return True
