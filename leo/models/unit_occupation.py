from odoo import api, fields, models
from .tenant import MONTHS


class UnitOccupation(models.Model):
    _name = 'leo.unit.occupation'
    _description = 'unit occupation'
    _rec_name = 'tenant_name'

    unit_id = fields.Many2one('leo.unit', string='Unit', required=True)
    tenant_id = fields.Many2one('leo.tenant', string='Tenant', required=True)
    tenant_name = fields.Char(related="tenant_id.name")
    month = fields.Selection(selection=MONTHS, required=True)
    month_name = fields.Char()
    year = fields.Char(required=True)
