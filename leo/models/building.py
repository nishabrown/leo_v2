from odoo import models, fields


class BuildingCommission(models.Model):
    _name = "leo.building.commission"
    _description = "building commission"
    _rec_name = 'amount'
    _inherit = ['mail.activity.mixin', 'mail.thread.cc']

    amount = fields.Float(string='Commission', digits=(5, 2), required=True, track_visibility='always')
    unit_type_id = fields.Many2one('leo.unit.type', string='Unit Type', required=True, track_visibility='always')
    building_id = fields.Many2one('leo.building', string='Building', required=True, track_visibility='always')


class Building(models.Model):
    _name = "leo.building"
    _description = "Buildings"
    _inherit = ['mail.activity.mixin', 'mail.thread.cc']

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
    building_commission_ids = fields.One2many('leo.building.commission', 'building_id', 'Commissions')
