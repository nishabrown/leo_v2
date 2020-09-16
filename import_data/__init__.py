from datetime import datetime

import odoorpc
import requests

host = 'https://legacy.leo-realtors.co.ke'

# Prepare the connection to the server
odoo = odoorpc.ODOO('www.app.leo-realtors.co.ke', 'jsonrpc+ssl', port=443)

# Login
odoo.login('leo', 'admin', '0F9wkmjyaAth')


def import_amenities(data, odoo):
    print('importting amenities')
    model = odoo.env['leo.amenity']
    search_ids = model.search([])
    odoo.execute_kw('leo.amenity', 'unlink', [search_ids])

    for item in data:
        model.create({
            'name': item['title'],
            'type': item['type']
        })
    print('finished import amenities')


def import_unit_types(data, odoo):
    print('importting unit types')
    model = odoo.env['leo.unit.type']
    search_ids = model.search([])
    odoo.execute_kw('leo.unit.type', 'unlink', [search_ids])
    for item in data:
        model.create({
            'name': item['title'],
            'rent_per_month': item['rent_per_month'],
            'initial_deposit': item['initial_deposit'],
            'commercial_unit': item['commercial_unit'],
        })
    print('finished import unit types')


def import_units(data, odoo, building_id):
    print('importting units')
    model = odoo.env['leo.unit']
    for item in data:
        unit_type_name = item['unit_type']['title']
        unit_type_id = odoo.env['leo.unit.type'].search([('name', '=', unit_type_name)])
        model.create({
            'name': item['name'],
            'number_of_bedrooms': item['number_of_bedrooms'],
            'number_of_bathrooms': item['number_of_bathrooms'],
            'space_in_metre_squared': item['space_in_metre_squared'],
            'building_id': building_id,
            'rent_per_month': item['rent_per_month'],
            'initial_deposit': item['initial_deposit'],
            'commercial': item['commercial_unit'],
            'unit_type_id': unit_type_id[0]
        })
    print('finished import units')


def import_income(data, odoo, building_id):
    print('importting income')
    model = odoo.env['leo.monthly.income']
    for item in data:
        model.create({
            'month': str(item['month']),
            'month_name': item['month_name'],
            'year': str(item['year']),
            'building_id': building_id,
            'actual_commission': item['actual_commission'],
            'estimated_commission': item['estimated_commission'],
            'actual_let_income': item['actual_let_income'],
            'estimated_let_income': item['estimated_let_income'],
        })
    print('finished import income')


def get_datetime(field):
    if field:
        try:
            return datetime.strptime(field, "%Y-%m-%dT%H:%M:%S.%fZ").strftime('%Y-%m-%d %H:%M:%S')
        except ValueError:
            return datetime.strptime(field, "%Y-%m-%d %H:%M:%S").strftime('%Y-%m-%d %H:%M:%S')
    return None


def import_payments(data, odoo, tenant_id):
    print('importing payments')
    model = odoo.env['leo.payment']
    for item in data:
        model.create({
            'name': item['number'],
            'amount': float(item['amount']),
            'month': str(item['month']),
            'month_name': item['month_name'],
            'year': item['year'],
            'date_of_payment': item['date_of_payment'],
            'type': item['type'],
            'balance_after_payments': float(item['balance_after_payments']),
            'tenant_id': tenant_id,
            'time': "{} {}".format(item['month_name'], item['year'])
        })
    print('finished importing payments')


def import_next_of_kin(data, odoo, tenant_id):
    print('importing next of kin')
    model = odoo.env['leo.tenant.next_of_kin']
    for item in data:
        model.create({
            'name': item['name'],
            'relation': item['relation'],
            'place_of_work': item['place_of_work'],
            'phone_number': item['telephone'],
            'tenant_id': tenant_id,
        })
    print('finished importing next of kin')


def import_occupation_records(data, odoo, tenant_id, building_id):
    print('importing tenant unit occupation')
    model = odoo.env['leo.unit.occupation']
    for item in data:
        unit_name = item['unit']['name']
        unit = odoo.env['leo.unit'].search([('name', '=', unit_name), ('building_id', '=', building_id)])
        model.create({
            'tenant_name': item['tenant_name'],
            'month': str(item['month']),
            'month_name': item['month_name'],
            'year': str(item['year']),
            'tenant_id': tenant_id,
            'unit_id': unit[0]
        })
    print('finished importing unit occupation')


def import_tenants(data, odoo, building_id):
    print('importting tenants')
    model = odoo.env['leo.tenant']
    for item in data:
        unit_name = item['unit']['name']
        unit = odoo.env['leo.unit'].search([('name', '=', unit_name), ('building_id', '=', building_id)])
        tenant_id = model.create({
            'name': item['name'],
            'id_no': item['id_no'],
            'email': item['email'],
            'marital_status': item['marital_status'],
            'building_id': building_id,
            'nationality': item['nationality'],
            'Physical_address': item['Physical_address'],
            'place_of_work': item['place_of_work'],
            'position': item['position'],
            'name_of_bank': item['name_of_bank'],
            'terminated_on': get_datetime(item['terminated_on']),
            'request_to_terminate': get_datetime(item['request_to_terminate']),
            'total_payable_deposit': item['total_payable_deposit'],
            'total_fine_balance': item['total_fine_balance'],
            'rent_balance': item['rent_balance'],
            'pin_number': item['pin_number'],
            'business_industry': item['business_industry'],
            'type': item['type'],
            'joined_on': item['joined_on'],
            'unit_id': unit[0],
            'show_unit': True,
            'migration': True,
        })
        import_payments(item['payments'], odoo, tenant_id)
        import_next_of_kin(item['next_of_kin'], odoo, tenant_id)
        import_occupation_records(item['unit_occupation'], odoo, tenant_id, building_id)

        if not item['terminated_on']:
            odoo.env['leo.unit'].write(unit, {
                'active_tenant_id': tenant_id,
                'active_tenant_name': item['name']
            })

    print('finished import units')


def import_commissions(data, odoo, building_id):
    print('importting commissions')
    model = odoo.env['leo.building.commission']
    for item in data:
        unit_type_name = item['unit_type']['title']
        unit_type_id = odoo.env['leo.unit.type'].search([('name', '=', unit_type_name)])
        model.create({
            'building_id': building_id,
            'unit_type_id': unit_type_id[0],
            'amount': item['commission']
        })

    print('finished commissions')


def import_buildings(data, odoo):
    print('importting buildings')
    model = odoo.env['leo.building']
    search_ids = model.search([])
    odoo.execute_kw('leo.building', 'unlink', [search_ids])
    for item in data:
        building = model.create({
            'name': item['name'],
            'plot_number': item['plot_number'],
            'location': item['location'],
            'landlord_name': item['landlord_name'],
            'landlord_mobile': item['landlord_mobile'],
            'caretaker_name': item['caretaker_name'],
            'caretaker_mobile': item['caretaker_mobile'],
            'guard_name': item['guard_name'],
            'guard_mobile': item['guard_mobile'],
            'account_name': item['account_name'],
            'account_number': item['account_number'],
            'bank': item['bank'],
            'bank_branch': item['bank_branch'],
            'rent_due_date': item['rent_due_date'],
            'penalty': item['penalty'],
            'water_deposit': item['water_deposit'],
            'notice_period_in_weeks': item['notice_period_in_weeks'],
            'income_payment_balance': item['income_payment_balance'],
        })
        import_commissions(item['commissions'], odoo, building)
        import_units(item['units'], odoo, building)
        import_tenants(item['tenants'], odoo, building)
        import_income(item['incomes'], odoo, building)
    print('finished import buildings')


# delete exisiting records first
print('delete foreign key records first')
occupation = odoo.env['leo.unit.occupation'].search([])
odoo.execute_kw('leo.unit.occupation', 'unlink', [occupation])
commission = odoo.env['leo.building.commission'].search([])
odoo.execute_kw('leo.building.commission', 'unlink', [commission])
units = odoo.env['leo.unit'].search([])
odoo.execute_kw('leo.unit', 'unlink', [units])
next_of_kin = odoo.env['leo.tenant.next_of_kin'].search([])
odoo.execute_kw('leo.tenant.next_of_kin', 'unlink', [next_of_kin])
monthly_income = odoo.env['leo.monthly.income'].search([])
odoo.execute_kw('leo.monthly.income', 'unlink', [monthly_income])
payments = odoo.env['leo.payment'].search([])
odoo.execute_kw('leo.payment', 'unlink', [payments])
tenants = odoo.env['leo.tenant'].search([])
odoo.execute_kw('leo.tenant', 'unlink', [tenants])
income = odoo.env['leo.monthly.income'].search([])
odoo.execute_kw('leo.monthly.income', 'unlink', [income])
#  fetch export data

response = requests.get(host + '/export-data')
data = response.json()
import_amenities(data['amenities'], odoo)
import_unit_types(data['unit_types'], odoo)
import_buildings(data['buildings'], odoo)
