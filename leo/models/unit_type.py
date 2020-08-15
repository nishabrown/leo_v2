from odoo import models, fields


class UnitType(models.Model):
    _name = "leo.unit.type"
    _description = "The different kind of unit types"

    name = fields.Char(string='Title', required=True)
    rent_per_month = fields.Float(required=True)
    initial_deposit = fields.Float(required=True)
    commercial_unit = fields.Boolean(required=True, default=False)
