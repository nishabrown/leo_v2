from odoo import models, api, fields


class ResUsers(models.Model):
    _inherit = ["res.users"]

    role = fields.Selection([
        ('admin', 'Admin'),
        ('secretary', 'Secretary')
    ], 'Role', required=True, default='secretary', help='The role of this user in the system')

    def __init__(self, pool, cr):
        """ Override of __init__ to add access rights on notification_email_send
            and alias fields. Access rights are disabled by default, but allowed
            on some specific fields defined in self.SELF_{READ/WRITE}ABLE_FIELDS.
        """
        cr.execute("alter table res_users add column if not exists role varchar not null default 'secretary';")
        init_res = super(ResUsers, self).__init__(pool, cr)
        # duplicate list to avoid modifying the original reference
        type(self).SELF_WRITEABLE_FIELDS = list(self.SELF_WRITEABLE_FIELDS)
        type(self).SELF_WRITEABLE_FIELDS.extend(['role'])
        # duplicate list to avoid modifying the original reference
        type(self).SELF_READABLE_FIELDS = list(self.SELF_READABLE_FIELDS)
        type(self).SELF_READABLE_FIELDS.extend(['role'])
        return init_res

    @api.model
    def create(self, values):
        user = super(ResUsers, self).create(values)
        user.sidebar_type = 'large'
        user.chatter_position = 'normal'
        return user
