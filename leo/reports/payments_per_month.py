import calendar

from odoo import models, fields, api, exceptions
from ..models.tenant import MONTHS


class PaymentPerMonth(models.TransientModel):
    _name = 'leo.reports.payment.per.month'
    _description = 'payment per month report'

    month = fields.Selection(selection=MONTHS, required=True)
    year = fields.Char(required=True)
    building_id = fields.Many2one('leo.building', 'Building', required=True)

    def fetch_report_notes(self):
        sql_query = """
                -- buildings
        select mm.body, mm.create_date
        from mail_message mm
                 inner join mail_message_subtype mms on mm.subtype_id = mms.id
        where message_type = 'comment'
          and mms.name = 'Note'
          and EXTRACT(month FROM "date") = %(month)s
          AND EXTRACT(year FROM "date") = %(year)s
          and model = 'leo.building'
          and res_id in (select lb.id
                         from leo_building lb
                         where lb.id = %(building_id)s)
        union
        -- units
        select mm.body, mm.create_date
        from mail_message mm
                 inner join mail_message_subtype mms on mm.subtype_id = mms.id
        where message_type = 'comment'
          and mms.name = 'Note'
          and EXTRACT(month FROM "date") = %(month)s
          AND EXTRACT(year FROM "date") = %(year)s
          and model = 'leo.unit'
          and res_id in (select lt.id
                         from leo_unit lt
                                  join leo_building lb on lt.building_id = lb.id
                         where lb.id = %(building_id)s)
        union
        -- tenants
        select mm.body, mm.create_date
        from mail_message mm
                 inner join mail_message_subtype mms on mm.subtype_id = mms.id
        where message_type = 'comment'
          and mms.name = 'Note'
          and EXTRACT(month FROM "date") = %(month)s
          AND EXTRACT(year FROM "date") = %(year)s
          and model = 'leo.tenant'
          and res_id in (select lt.id
                         from leo_tenant lt
                                  join leo_building lb on lt.building_id = lb.id
                         where lb.id = %(building_id)s)
        union
        -- payments
        select mm.body, mm.create_date
        from mail_message mm
                 inner join mail_message_subtype mms on mm.subtype_id = mms.id
        where message_type = 'comment'
          and mms.name = 'Note'
          and EXTRACT(month FROM "date") = %(month)s
          AND EXTRACT(year FROM "date") = %(year)s
          and model = 'leo.payment'
          and res_id in (select lp.id
                         from leo_payment lp
                                  join leo_tenant lt on lp.tenant_id = lt.id
                                  join leo_building lb on lt.building_id = lb.id
                         where lb.id = %(building_id)s)
        order by create_date desc;
        """
        self.env.cr.execute(sql_query, {'month': int(self.month),
                                        'year': int(self.year),
                                        'building_id': self.building_id.id})
        return self.env.cr.dictfetchall()

    def fetch_report(self):
        sql_query = """
        SELECT DISTINCT COALESCE(p.amount, 0)                 AS rent_paid,
                t.name                                AS tenant,
                t.id                                  AS tenant_id,
                b.name                                AS building,
                ut.name                               AS title,
                u.rent_per_month,
                u.initial_deposit                     AS initial_deposit,
                u.name                                AS suite,
                (u.rent_per_month + u.initial_deposit) AS total_due,
                COALESCE(t.rent_balance, 0) AS rent_arrears,
                COALESCE(p.balance_after_payments, 0) AS arrears,
                (SELECT bc.amount AS commission
                    FROM leo_building_commission bc
                    WHERE bc.building_id = b.id
                      AND bc.unit_type_id = ut.id) AS commission_percent,
                (SELECT COALESCE(SUM(pm.amount), 0)
                    FROM leo_payment pm
                    WHERE CAST(pm.month AS INTEGER) = %(month)s
                      AND CAST(pm.year AS INTEGER) = %(year)s
                      AND pm.tenant_id = t.id) AS amount_banked,
                COALESCE(t.total_payable_deposit, 0)  AS deposit_paid
FROM leo_tenant t
         INNER JOIN leo_building b ON
    t.building_id = b.id
         INNER JOIN leo_unit u ON
    t.unit_id = u.id
         INNER JOIN leo_unit_type ut ON
    u.unit_type_id = ut.id
         LEFT JOIN leo_payment p ON
        p.tenant_id = t.id AND CAST(p.month AS INTEGER) = %(month)s  AND CAST(p.year AS INTEGER) = %(year)s
    WHERE b.id = %(building_id)s
      AND t.joined_on <= %(end_month)s
      AND ((t.terminated_on >= %(start_month)s AND t.terminated_on <= %(end_month)s) OR t.terminated_on is null);
        """
        self.env.cr.execute(sql_query, {'month': int(self.month),
                                        'year': int(self.year),
                                        'end_month': "{}-{}-{}".format(self.year, self.month,
                                                                       calendar.monthrange(int(self.year),
                                                                                           int(self.month))[1]),
                                        'start_month': "{}-{}-{}".format(self.year, self.month,
                                                                         calendar.monthrange(int(self.year),
                                                                                             int(self.month))[0]),
                                        'building_id': self.building_id.id})
        return self.env.cr.dictfetchall()

    def generate_report(self):
        total_amounts = {
            'rent_arrears': 0,
            'penalty': 0,
            'rent_per_month': 0,
            'initial_deposit': 0,
            'total_due': 0,
            'rent_paid': 0,
            'arrears': 0,
            'mgt_fee': 0,
            'deposit_paid': 0,
            'amount_banked': 0,
        }
        for item in self.fetch_report():
            total_amounts['rent_arrears'] += item['rent_arrears']
            total_amounts['rent_per_month'] += item['rent_per_month']
            total_amounts['initial_deposit'] += item['initial_deposit']
            total_amounts['total_due'] += item['total_due']
            total_amounts['rent_paid'] += item['rent_paid']
            total_amounts['arrears'] += item['arrears']
            total_amounts['mgt_fee'] += item['rent_paid'] * (item['commission_percent'] / 100)
            total_amounts['deposit_paid'] += item['deposit_paid']
            total_amounts['amount_banked'] += item['amount_banked']

        data = {
            'model': 'leo.building',
            'report_data': self.fetch_report(),
            'notes': self.fetch_report_notes(),
            'totals': total_amounts,
            'month_name': calendar.month_name[int(self.month)],
            'year': self.year,
            'building_name': self.building_id.name
        }
        return self.env.ref('leo.payment_per_month').with_context(landscape=True).report_action(self, data=data)


class PaymentPerMonthReport(models.AbstractModel):
    _name = 'report.leo.payments_per_month_report'
    _description = "payments per month report"

    @api.model
    def _get_report_values(self, docids, data=None):
        return {
            'doc_model': 'leo.building',
            'data': data['report_data'],
            'notes': data['notes'],
            'totals': data['totals'],
            'month_name': data['month_name'],
            'year': data['year'],
            'building_name': data['building_name']
        }
