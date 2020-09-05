from odoo import api, fields, models


class LetIncome(models.Model):
    _name = 'leo.let.income'
    _description = 'let income'

    duration_in_months = fields.Integer(required=True)
    percentage_charge = fields.Float(required=True, digits=(5, 2))
    building_id = fields.Many2one('leo.building', required=True)
    unit_type_id = fields.Many2one('leo.unit.type', required=True)
