from odoo import models, fields, api
from odoo.addons.leo.models.invoice import daily_transactions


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

    @api.model
    def create(self, vals_list):
        res = super(Expense, self).create(vals_list=vals_list)
        daily_record = daily_transactions(self.env, res.date, res.branch_id.id if res.branch_id else None)
        if daily_record:
            daily_record.expenses += res.amount
            daily_record.gross_profit = daily_record.payments - daily_record.expenses
        else:
            self.env['leo.daily_transactions'].create({
                'date': res.date,
                'expenses': res.amount,
                'gross_profit': -res.amount,
                'branch_id': res.branch_id.id if res.branch_id else None
            })
        return res

    def write(self, vals):
        daily_record = daily_transactions(self.env, self.date, self.branch_id.id if self.branch_id else None)
        if daily_record:
            daily_record.expenses -= self.amount
            daily_record.gross_profit = daily_record.payments - daily_record.expenses
        res = super(Expense, self).write(vals)
        if daily_record:
            daily_record.expenses += self.amount
            daily_record.gross_profit = daily_record.payments - daily_record.expenses
        else:
            self.env['leo.daily_transactions'].create({
                'date': self.date,
                'expenses': self.amount,
                'gross_profit': -self.amount,
                'branch_id': self.branch_id.id if self.branch_id else None
            })
        return res

    def unlink(self):
        for record in self:
            daily_record = daily_transactions(self.env, record.date, record.branch_id.id if record.branch_id else None)
            if daily_record:
                daily_record.expenses -= record.amount
                daily_record.gross_profit = daily_record.payments - daily_record.expenses
        res = super(Expense, self).unlink()
        return res
