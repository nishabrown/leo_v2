from odoo import models, fields


class Tenant(models.Model):
    _name = 'leo.tenant'
    _description = 'Tenant Record'

    name = fields.Char(required=True)
    id_no = fields.Char()
    email = fields.Char()
    tel = fields.Char()
    marital_status = fields.Selection([
            ('single', 'Single'),
            ('married', 'Married'),
            ('divorced', 'Divorced'),
            ('widowed', 'Widowed'),
            ('separated', 'Separated'),
            ('registered', 'Registered'),
            ('partnership', 'Partnership')
        ])
    no_of_children = fields.Integer(string="No. of Children")
    nationality = fields.Char()
    Physical_address = fields.Char(string="Physical address")
    place_of_work = fields.Char(string="Place of Work")
    position = fields.Char()
    name_of_bank = fields.Char(string="Name of Bank")
    unit_id = fields.Many2one('leo.unit', string='Unit')
    building_id = fields.Many2one('leo.building', string="Building")
    terminated_on = fields.Datetime(string="Terminated On")
    request_to_terminate = fields.Datetime(string="Request to Terminate")
    paid_deposit = fields.Float(digits=(10, 2))
    total_payable_deposit = fields.Float(digits=(10, 2))
    joined_on = fields.Date(string="Joined On")
    total_fine_balance = fields.Float(digits=(10, 2))
    rent_balance = fields.Float(digits=(10, 2))
    pin_number = fields.Char(string="Pin Number")
    business_industry = fields.Char(string="Industry")
    type = fields.Selection([('individual', 'Individual'), ('business', 'Business')])
