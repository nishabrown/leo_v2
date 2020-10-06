from odoo import models, fields, api


class Branch(models.Model):
    _name = 'leo.business.branch'
    _description = 'Branch'

    name = fields.Char(required=True)
