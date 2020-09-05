from odoo import api, fields, models, exceptions


class TerminateTenant(models.TransientModel):
    _name = 'leo.terminate.tenant.wizard'
    _description = 'Terminate Tenant'

    termination_period = fields.Selection(selection=[
        ('immediately', 'Terminate Immediately (The tenant contract will be terminated immediately!)'),
        ('notice', 'Generate termination notice (The tenant contract will be terminated after one month notice.)'),
    ], string='How To Terminate', default='immediately', required=True)

    date = fields.Date(required=True)

    def terminate(self):
        tenants = self.env['leo.tenant'].browse(self.env.context.get('active_ids'))
        for tenant in tenants:
            if tenant.terminated_on:
                self.env.user.notify_danger(
                    title='Termination error',
                    message='This user has already been terminated', sticky=True)
            if self.termination_period == 'immediately':
                tenant.terminated_on = self.date
                tenant.unit_id.active_tenant_name = ''
                tenant.unit_id.active_tenant_id = None
            elif self.termination_period == 'notice':
                tenant.request_to_terminate = self.date
        return True
