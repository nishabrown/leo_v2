from odoo import api, fields, models


class TenantNextOfKin(models.Model):
    _name = 'leo.tenant.next_of_kin'
    _description = 'tenant next of kin'

    name = fields.Char(required=True)
    relation = fields.Char(required=True)
    place_of_work = fields.Char()
    phone_number = fields.Char(required=True)
    email = fields.Char()
    tenant_id = fields.Many2one('leo.tenant', string='Tenant')
