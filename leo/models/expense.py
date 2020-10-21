from odoo import models, fields, api


class ExpenseCategory(models.Model):
    _name = 'leo.expense.category'
    _description = 'Expense Category'

    name = fields.Char(required=True)
    description = fields.Text(help="What is this category of expenses about")


class Expense(models.Model):
    _name = 'leo.expense'
    _description = 'Expense'
    _inherit = ['mail.activity.mixin', 'mail.thread.cc']

    name = fields.Char(string='Description', required=True)
    amount = fields.Float(required=True, help='Amount spent')
    category_id = fields.Many2one('leo.expense.category', 'Expense Category', required=True)
    date = fields.Date(required=True)
    narration = fields.Text(help='Extra details about the expense')
    branch_id = fields.Many2one('leo.business.branch', 'Branch')
