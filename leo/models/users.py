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
        role = values['role']
        if role == 'admin':
            admin_group = self.env.ref('leo.leo_admin')
            admin_group.write({
                'users': [(4, user.id)]
            })
        else:
            secretary_group = self.env.ref('leo.leo_secretary')
            secretary_group.write({
                'users': [(4, user.id)]
            })
        user.write({
            'sidebar_type': 'large',
            'chatter_position': 'normal'
        })
        return user

    def write(self, vals):
        write_res = super(ResUsers, self).write(vals)
        for user in self:
            if 'role' in vals:
                role = vals['role']
                admin_group = self.env.ref('leo.leo_admin')
                secretary_group = self.env.ref('leo.leo_secretary')
                if role == 'admin':
                    secretary_group.write({
                        'users': [(3, user.id)]
                    })
                    admin_group.write({
                        'users': [(4, user.id)]
                    })
                else:
                    admin_group.write({
                        'users': [(3, user.id)]
                    })
                    secretary_group.write({
                        'users': [(4, user.id)]
                    })
        return write_res
