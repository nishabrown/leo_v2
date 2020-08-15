from odoo import models, fields


class Amenity(models.Model):
    _name = "leo.amenity"
    _description = "The amenities offered in a unit or building"

    name = fields.Char(string='Title', required=True)
    type = fields.Char(string='Type')
