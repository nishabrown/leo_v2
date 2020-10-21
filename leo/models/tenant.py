import uuid
from datetime import datetime

from odoo import models, fields, api

import calendar

MONTHS = [('1', 'January'), ('2', 'February'), ('3', 'March'), ('4', 'April'), ('5', 'May'), ('6', 'June'),
          ('7', 'July'),
          ('8', 'August'), ('9', 'September'), ('10', 'October'), ('11', 'November'), ('12', 'December'), ]


class Contact(models.Model):
    _name = 'leo.tenant.contact'
    _description = 'Tenant Contact'

    name = fields.Char(required=True)
    phone_number = fields.Char()
    email = fields.Char()
    tenant_id = fields.Many2one('leo.tenant', required=True)


class Tenant(models.Model):
    _name = 'leo.tenant'
    _description = 'Tenants'
    _order = "joined_on desc"
    _inherit = ['mail.activity.mixin', 'mail.thread.cc']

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
    total_payable_deposit = fields.Float(digits=(10, 2))
    joined_on = fields.Date(string="Date Joined", required=True)
    total_fine_balance = fields.Float(digits=(10, 2))
    rent_amount = fields.Float(digits=(10, 2))
    rent_balance = fields.Float(digits=(10, 2), default=0, string='Rent Due')
    pin_number = fields.Char(string="Pin Number")
    business_industry = fields.Char(string="Industry")
    type = fields.Selection([('individual', 'Individual'), ('business', 'Business')], default='individual')
    commercial = fields.Boolean(default=False, related="unit_id.commercial")
    contact_ids = fields.One2many('leo.tenant.contact', 'tenant_id')
    next_of_kin_ids = fields.One2many('leo.tenant.next_of_kin', 'tenant_id')
    show_unit = fields.Boolean()
    show_type = fields.Boolean()
    # initial payment period
    from_month = fields.Selection(selection=MONTHS, string='Month', default=str(datetime.now().month))

    from_year = fields.Char(string='Year', default=str(datetime.now().year))

    to_month = fields.Selection(selection=MONTHS, string='Month', default=str(datetime.now().month))

    to_year = fields.Char(string='Year', default=str(datetime.now().year))

    payments_count = fields.Integer(compute='_get_payment_count')

    terminated = fields.Boolean(compute='_get_terminated')
    migration = fields.Boolean(default=False)
    branch_id = fields.Many2one('leo.business.branch', related='building_id.branch_id', store=True)

    def _get_payment_count(self):
        count = self.env['leo.payment'].search_count([('tenant_id', '=', self.id)])
        self.payments_count = count

    def _get_terminated(self):
        for tenant in self:
            if tenant.terminated_on:
                tenant.terminated = True
            else:
                tenant.terminated = False

    def open_tenant_payments(self):
        return {
            'name': "payments",
            'view_mode': 'tree,form',
            'res_model': 'leo.payment',
            'view_id': False,
            'type': 'ir.actions.act_window',
            'domain': [('tenant_id', '=', self.id)],
        }

    @api.onchange('building_id')
    def _onchange_building_id(self):
        if self.building_id:
            self.show_unit = True
        return {'domain': {'unit_id': [('building_id', '=', self.building_id.id), '|',
                                       ('active_tenant_id', '=', None),
                                       ('active_tenant_id', '=', 0)]}}

    @api.onchange('unit_id')
    def _onchange_unit_id(self):
        if self.unit_id:
            self.show_type = True

    @api.onchange('joined_on', 'unit_id')
    def _onchange_joined_on(self):
        if self.unit_id and self.building_id and self.joined_on and not self.create_date:
            day_of_the_month = int(self.joined_on.strftime("%d"))
            if day_of_the_month > 15:
                remaining_days = 30 - day_of_the_month
                rent_payable = (self.unit_id.rent_per_month / 30) * remaining_days
            else:
                rent_payable = self.unit_id.rent_per_month

            if self.unit_id.commercial:
                rent_payable += self.unit_id.rent_per_month * 2

            self.rent_amount = rent_payable
            self.total_payable_deposit = self.unit_id.initial_deposit

    @api.model
    def create(self, vals_list):
        if not vals_list.get('migration', False):
            vals_list['rent_balance'] = vals_list.get('rent_amount', 0)
            tenant = super(Tenant, self).create(vals_list)
            joined_on = datetime.strptime(vals_list.get('joined_on'), "%Y-%m-%d")
            month = joined_on.month
            year = joined_on.year
            time = "{} {}".format(calendar.month_name[month], year)
            self.env['leo.payment'].create([{
                'name': uuid.uuid4().hex[:10].upper(),
                'amount': vals_list.get('rent_amount', 0),
                'month': str(month),
                'month_name': calendar.month_name[month],
                'year': str(year),
                'date_of_payment': vals_list.get('joined_on'),
                'type': 'rent',
                'tenant_id': tenant.id,
                'time': time
            }, {
                'name': uuid.uuid4().hex[:10].upper(),
                'amount': vals_list.get('total_payable_deposit', 0),
                'month': str(month),
                'month_name': calendar.month_name[month],
                'year': str(year),
                'date_of_payment': vals_list.get('joined_on'),
                'type': 'deposit',
                'tenant_id': tenant.id,
                'time': time
            }])
            tenant.unit_id.active_tenant_id = tenant.id
            tenant.unit_id.active_tenant_name = tenant.name
            return tenant

    def write(self, vals):
        self.unit_id.active_tenant_id = None
        self.unit_id.active_tenant_name = None
        super(Tenant, self).write(vals)
        self.unit_id.active_tenant_id = self.id
        self.unit_id.active_tenant_name = self.name
