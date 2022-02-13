from odoo import models, fields


class ResPartner(models.Model):
    _inherit = 'res.partner'

    signup_token = fields.Char(copy=False, groups="leo.leo_manager")
    signup_type = fields.Char(string='Signup Token Type', copy=False, groups="leo.leo_manager")
    signup_expiration = fields.Datetime(copy=False, groups="leo.leo_manager")
