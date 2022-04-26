from odoo import models, fields, api, exceptions
from ..models.tenant import MONTHS


class Building(models.TransientModel):
    _name = 'leo.building.wizard'
    _description = 'Clear all the remaining balances for all the tenants in this building'

    def clear_balances(self):
        building_ids = self.env.context.get('active_ids')
        for building_id in building_ids:
            units = self.env['leo.unit'].search([('building_id', '=', building_id)])
            for unit in units:
                tenants = self.env['leo.tenant'].search([('unit_id', '=', unit.id)])
                for tenant in tenants:
                    tenant.rent_balance = 0
        self.env.user.notify_success(
            title='Success',
            message='Rent due balances updated successfully',
            sticky=False)
        return True
