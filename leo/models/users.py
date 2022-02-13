from odoo import models, api


class ResUsers(models.Model):
    _inherit = "res.users"

    @api.model
    def create(self, values):
        user = super(ResUsers, self).create(values)
        user.sidebar_type = 'large'
        user.chatter_position = 'normal'
        return user
