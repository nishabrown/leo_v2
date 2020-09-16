import calendar

from odoo import models, fields, api, exceptions
from ..models.tenant import MONTHS


class PaymentPerMonth(models.TransientModel):
    _name = 'leo.reports.payment.per.month'
    _description = 'payment per month report'

    month = fields.Selection(selection=MONTHS, required=True)
    year = fields.Char(required=True)
    building_id = fields.Many2one('leo.building', 'Building', required=True)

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
                (
                    u.rent_per_month + u.initial_deposit
                    )                                 AS total_due,
                COALESCE(t.rent_balance, 0)           AS rent_arrears,
                COALESCE(p.balance_after_payments, 0) AS arrears,
                (
                    SELECT bc.amount AS commission
                    FROM leo_building_commission bc
                    WHERE bc.building_id = b.id
                      AND bc.unit_type_id = ut.id
                )                                     AS commission_percent,
                (
                    SELECT COALESCE(SUM(pm.amount), 0)
                    FROM leo_payment pm
                    WHERE EXTRACT(MONTH FROM pm.date_of_payment) = %(month)s
                      AND EXTRACT(MONTH FROM pm.date_of_payment) = %(year)s
                      AND pm.tenant_id = t.id
                )                                     AS amount_banked,
                COALESCE(t.total_payable_deposit, 0)  AS deposit_paid
FROM leo_tenant t
         INNER JOIN leo_building b ON
    t.building_id = b.id
         INNER JOIN leo_unit u ON
    t.unit_id = u.id
         INNER JOIN leo_unit_type ut ON
    u.unit_type_id = ut.id
         LEFT JOIN leo_payment p ON
        p.tenant_id = t.id AND EXTRACT(MONTH FROM p.date_of_payment) = %(month)s  AND EXTRACT(YEAR FROM p.date_of_payment) = %(year)s
WHERE b.id = %(building_id)s
  AND (EXTRACT(MONTH FROM t.joined_on) <= %(month)s AND (EXTRACT(YEAR FROM t.joined_on) <= %(year)s))
  AND (
        (EXTRACT(MONTH FROM t.terminated_on) = %(month)s AND EXTRACT(YEAR FROM t.terminated_on) = %(year)s)
        OR t.terminated_on is null
    );
        """
        self.env.cr.execute(sql_query, {'month': int(self.month),
                                        'year': int(self.year),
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
            'totals': total_amounts,
            'month_name': calendar.month_name[int(self.month)],
            'year': self.year,
            'building_name': self.building_id.name
        }
        return self.env.ref('leo.payment_per_month').with_context(landscape=True).report_action(self, data=data)


class PaymentPerMonthReport(models.AbstractModel):
    _name = 'report.leo.payments_per_month_report'

    @api.model
    def _get_report_values(self, docids, data=None):
        print(data['report_data'])
        return {
            'doc_model': 'leo.building',
            'data': data['report_data'],
            'totals': data['totals'],
            'month_name': data['month_name'],
            'year': data['year'],
            'building_name': data['building_name']
        }
