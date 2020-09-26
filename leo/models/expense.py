from odoo import models, fields, api


class ExpenseCategory(models.Model):
    _name = 'leo.expense.category'
    _description = 'Expense Category'

    name = fields.Char(required=True)
    description = fields.Text(help="What is this category of expenses about")
