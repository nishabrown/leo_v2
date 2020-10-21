from odoo import models, fields, api


class Unit(models.Model):
    _name = "leo.unit"
    _description = "Units"
    _inherit = ['mail.activity.mixin', 'mail.thread.cc']

    name = fields.Char(string='Title', required=True)
    number_of_bedrooms = fields.Char(string='Number of Bedrooms')
    number_of_bathrooms = fields.Char(string='Number of Bathrooms')
    space_in_metre_squared = fields.Char(string='Space in Meters Squared')
    unit_type_id = fields.Many2one('leo.unit.type', string='Unit Type', required=True)
    building_id = fields.Many2one('leo.building', string='Building', required=True)
    rent_per_month = fields.Float(string='Rent per Month', required=True, digits=(8, 2))
    initial_deposit = fields.Float(string='Initial Deposit', required=True, digits=(8, 2))
    active_tenant_id = fields.Integer(string='Active Tenant ID')
    active_tenant_name = fields.Char(string='Current Tenant')
    status = fields.Char(compute='_compute_status')
    commercial = fields.Boolean(default=False)
    branch_id = fields.Many2one('leo.business.branch', related='building_id.branch_id', store=True)

    def name_get(self):
        res = []
        for field in self:
            res.append((field.id, '%s (%s)' % (field.name, field.building_id.name)))
        return res

    @api.depends('active_tenant_id')
    def _compute_status(self):
        for record in self:
            if not record.active_tenant_id:
                record.status = "Available"
            else:
                record.status = "Occupied"

    @api.onchange('unit_type_id')
    def _onchange_unit_type(self):
        unit_type = self.unit_type_id
        self.commercial = unit_type.commercial_unit
        self.rent_per_month = unit_type.rent_per_month
        self.initial_deposit = unit_type.initial_deposit
