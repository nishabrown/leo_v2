from odoo import models, fields


class Building(models.Model):
    _name = "leo.building"
    _description = "Managed buildings"

    name = fields.Char(string='Title', required=True)
    plot_number = fields.Char(string='Plot Number')
    location = fields.Char()
    landlord_name = fields.Char(string='Landlord Name')
    landlord_mobile = fields.Char(string='Landlord Mobile')
    caretaker_name = fields.Char(string='Caretaker Name')
    caretaker_mobile = fields.Char(string='Caretaker Mobile')
    guard_name = fields.Char(string='Guard Name')
    guard_mobile = fields.Char(string='Guard Mobile')
    account_name = fields.Char(string='Account Name')
    account_number = fields.Char(string='Account Number')
    bank = fields.Char(string='Bank')
    bank_branch = fields.Char(string='Bank Branch')
    rent_due_date = fields.Integer(string='Rent Due Day')
    penalty = fields.Float(string='Late Rent Penalty', )
    water_deposit = fields.Float(string='Water Deposit')
    notice_period_in_weeks = fields.Integer(string='Contract Termination Notice In Weeks')
    income_payment_balance = fields.Float(string='Income Payment Balance')
