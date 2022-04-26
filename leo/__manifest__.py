# -*- coding: utf-8 -*-
{
    'name': "Leo Realtors",

    'summary': """
        This module holds all the code around Leo Realtors""",

    'author': "LEX",
    'website': "http://www.yourcompany.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/13.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Property Management',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base', 'web', 'mail', 'smile_audit', 'muk_web_theme', 'odoo-debrand', 'board', 'odoo_web_login',
                'web_tree_many2one_clickable', 'web_notify',
                'disable_odoo_online', 'website', 'contacts'],

    # always loaded
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',

        'wizards/create_payment.xml',
        'wizards/update_rent_due.xml',
        'wizards/terminate_tenant.xml',
        'wizards/print_receipt.xml',
        'wizards/clear_tenants_balances.xml',

        'data/actions.xml',
        'views/management.xml',
        'views/views.xml',
        'views/templates.xml',
        'views/amenities.xml',
        'views/users.xml',
        'views/dashboard.xml',
        'views/hide_menus.xml',
        'views/unit_types.xml',
        'views/buildings.xml',
        'views/building_commission.xml',
        'views/logs.xml',
        'views/units.xml',
        'views/tenants.xml',
        'views/payments.xml',
        'views/income.xml',
        'views/website.xml',
        'views/companies.xml',
        'reports/payments_per_month.xml',
        'reports/reports.xml',

        'reports/payments_per_month_qweb.xml',
        'data/data.xml',
        'views/valuation.xml',
        'views/invoices.xml',
        'views/invoices_payments.xml',
        'views/expense_categories.xml',
        'views/expenses.xml',
        'views/contacts.xml',
        'views/branches.xml',
        'reports/invoice_qweb.xml'
    ],
    'qweb': ['static/src/xml/main_template.xml'],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
    'application': True,
    'installable': True
}
