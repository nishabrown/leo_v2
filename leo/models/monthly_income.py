from odoo import api, fields, models

from .tenant import MONTHS


class MonthlyIncome(models.Model):
    _name = 'leo.monthly.income'
    _description = 'Monthly Income'

    month = fields.Selection(selection=MONTHS)
    month_name = fields.Char()
    year = fields.Char()
    paid = fields.Float(default=0)
    actual_commission = fields.Float(default=0)
    estimated_commission = fields.Float(default=0)
    actual_let_income = fields.Float(default=0)
    estimated_let_income = fields.Float(default=0)
    amount_paid = fields.Float(default=0)
    building_id = fields.Many2one('leo.building', required=True, string='Building')

    def name_get(self):
        res = []
        for field in self:
            res.append((field.id, '%s, %s %s' % (field.building_id.name, field.month_name, field.year)))
        return res
