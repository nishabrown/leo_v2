# implement a way to generate daily calculations

from odoo import models, fields, api


class DailyTransactions(models.Model):
    _name = 'leo.daily_transactions'
    _description = 'Daily Transactions'

    date = fields.Date(required=True)
    payments = fields.Float(digits=(10, 2), default=0)
    expenses = fields.Float(digits=(10, 2), default=0)
    gross_profit = fields.Float(digits=(10, 2), default=0)
    branch_id = fields.Many2one('leo.business.branch', 'Branch')
