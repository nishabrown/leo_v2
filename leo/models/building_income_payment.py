from odoo import api, fields, models
from .tenant import MONTHS


class BuildingIncomePayment(models.Model):
    _name = 'leo.building.income.payment'
    _description = 'Building Income Payment'

    building_id = fields.Many2one('leo.building', string='Building')
    month = fields.Selection(selection=MONTHS)
    month_name = fields.Char()
    year = fields.Char()
    amount = fields.Float(string='Amount', digits=(10, 2), required=True)
    date_of_payment = fields.Date(required=True)
