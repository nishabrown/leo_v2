import calendar

from odoo import api, fields, models

from .tenant import MONTHS


class MonthlyIncome(models.Model):
    _name = 'leo.monthly.income'
    _description = 'Monthly Income'
    _inherit = ['mail.activity.mixin', 'mail.thread.cc']

    month = fields.Selection(selection=MONTHS, required=True)
    month_name = fields.Char()
    year = fields.Char(required=True)
    date_of_payment = fields.Date()
    actual_commission = fields.Float(default=0)
    estimated_commission = fields.Float(default=0)
    actual_let_income = fields.Float(default=0)
    estimated_let_income = fields.Float(default=0)
    amount_paid = fields.Float(default=0, required=True)

    estimated_income = fields.Float(compute='_calculate_estimated_income')
    actual_income = fields.Float(compute='_calculate_actual_income')
    building_id = fields.Many2one('leo.building', required=True, string='Building')

    time = fields.Char()
    branch_id = fields.Many2one('leo.business.branch', related='building_id.branch_id', store=True)

    def name_get(self):
        res = []
        for field in self:
            res.append((field.id, '%s, %s %s' % (field.building_id.name, field.month_name, field.year)))
        return res

    @api.depends('estimated_commission', 'estimated_let_income')
    def _calculate_estimated_income(self):
        for record in self:
            record.estimated_income = record.estimated_let_income + record.estimated_commission

    @api.depends('actual_let_income', 'actual_commission')
    def _calculate_actual_income(self):
        for record in self:
            record.actual_income = record.actual_let_income + record.actual_commission

    @api.model
    def create(self, vals_list):
        if not vals_list.get('migration', False):
            month_name = calendar.month_name[int(vals_list.get('month'))]
            vals_list['month_name'] = month_name
            vals_list['time'] = "{} {}".format(month_name, vals_list.get('year'))
            payment = super(MonthlyIncome, self).create(vals_list)
            return payment

    def write(self, vals):
        if vals.get('month') or vals.get('year'):
            month_name = calendar.month_name[int(vals.get('month', self.month))]
            vals['month_name'] = month_name
            vals['time'] = "{} {}".format(month_name, vals.get('year', self.year))
        write_result = super(MonthlyIncome, self).write(vals)
        return write_result
