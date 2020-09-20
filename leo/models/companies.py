from odoo import models, fields


class Company(models.Model):
    _inherit = 'res.company'

    tax_percentage = fields.Float(digits=(5, 2))

    def __init__(self, pool, cr):
        cr.execute("""
                        ALTER TABLE res_company
                         ADD COLUMN if not exists tax_percentage decimal(5,2);
                    """)
        return super(Company, self).__init__(pool, cr)
