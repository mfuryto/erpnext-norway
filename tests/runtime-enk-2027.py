"""Native 2027 sources and closing; explicit missing catalogue, no 2026 relabel.

Uses existing Asset, invoices, Journal Entry, reports and Period Closing Voucher.
All data is synthetic; no provider or tax-authority network calls.
"""
import hashlib
import json
import os
import sys
from dataclasses import asdict
from decimal import Decimal as D
from pathlib import Path

import frappe
os.chdir('/home/frappe/frappe-bench/sites')
frappe.init(site='accounting', sites_path='/home/frappe/frappe-bench/sites')
frappe.connect()
frappe.set_user('Administrator')
frappe.local.lang = 'nb'
frappe.conf.host_name = 'http://frontend:8080'
from frappe.utils.file_manager import save_file
from frappe.desk.query_report import run as run_report, export_query
from frappe.utils.password import update_password
from erpnext_norway import enk_tax as tax, enk_catalog, vat
from erpnext_norway.enk_journal import EFFECT
from erpnext.assets.doctype.asset.depreciation import make_depreciation_entry
from erpnext.controllers.sales_and_purchase_return import make_return_doc
from erpnext.accounts.doctype.payment_entry.payment_entry import get_payment_entry

C = 'Runtime ENK 2027'
OWNER = 'runtime-enk-2027@example.invalid'
EVIDENCE = 'runtime_enk_2027'


def snapshot():
    b = tax.collect(C, '2027')
    b['pools'] = [asdict(p) for p in b['pools']]
    return json.loads(frappe.as_json(b))


def check():
    assert 'System Manager' not in frappe.get_roles()
    b = snapshot()
    assert b['year'] == 2027
    assert b['book_profit'] == 98000 and b['tax_profit'] == 88000, b
    assert b['book_depreciation'] == 20000 and b['tax_depreciation'] == 30000
    assert b['person_income']['person_income'] == 86000
    assert b['pools'][0]['acquisitions'] == 100000 and b['pools'][0]['closing_balance'] == 70000
    assert b['annual_posts'] == [] and b['annual_accounts']
    assert all(row['code'] == row['category'] == '' for row in b['annual_accounts'])
    for doctype in ('Sales Invoice', 'Purchase Invoice'):
        invoices = frappe.get_list(doctype, filters={'company': C}, fields=['name', 'is_return', 'outstanding_amount', 'return_against'])
        assert len(invoices) == 2
        original = next(r for r in invoices if not r.is_return)
        credit = next(r for r in invoices if r.is_return)
        assert original.outstanding_amount == 0 and credit.return_against == original.name
    assert frappe.db.count('Payment Entry', {'company': C, 'docstatus': 1}) == 2
    warning = enk_catalog.unavailable_message(2027)
    assert warning in b['issues']
    assert not enk_catalog.fields(2027) and len(enk_catalog.fields(2026)) == 131
    # Recorded account-year mappings remain stored, but cannot become qualified
    # 2027 codes in the absence of the actual official catalogue.
    mapped = frappe.get_doc('Account', frappe.db.get_value('Account', {'company': C, 'account_number': '3020'}))
    assert [r.year for r in mapped.get(enk_catalog.MAPPING)] == [2026, 2027]
    report = run_report('Norsk ENK-grunnlag', filters={'company': C, 'fiscal_year': '2027', 'show_accounts': 1}, ignore_prepared_report=True)
    assert warning in report['message'] and 'NOK og 2027' in report['message']
    assert not any(r.get('section') == 'Næringsposter — bokført' for r in report['result'])
    assert next(r for r in report['result'] if r.get('description') == 'Beregnet næringsresultat')['amount'] == 88000
    # Native export carries the same warning as report rows, with no fake posts.
    previous_form, previous_response = frappe.local.form_dict, frappe.local.response
    try:
        frappe.local.form_dict = frappe._dict(report_name='Norsk ENK-grunnlag', file_format_type='CSV',
            filters=frappe.as_json({'company': C, 'fiscal_year': '2027', 'show_accounts': 1}))
        frappe.local.response = frappe._dict()
        export_query()
        content = frappe.local.response.filecontent
        text = content.decode('utf-8-sig') if isinstance(content, bytes) else content
        assert warning in text and 'Beregnet næringsresultat' in text and 'Næringsposter — bokført' not in text
    finally:
        frappe.local.form_dict, frappe.local.response = previous_form, previous_response
    return b


def negative_cases(facts, asset_name):
    for fiscal_year in ('2028',):
        try:
            tax.company_year(frappe._dict(company=C, fiscal_year=fiscal_year))
        except frappe.ValidationError as error:
            assert 'kalenderåret 2026 eller 2027' in str(error)
        else:
            raise AssertionError('Unqualified fiscal year accepted: ' + fiscal_year)
    frappe.db.savepoint('enk_2027_partial_year')
    try:
        # Simulate an imported/changed fiscal-year source; never change the
        # core's Fiscal Year validation or leave this alteration committed.
        frappe.db.set_value('Fiscal Year', '2027', 'year_start_date', '2027-07-01')
        try:
            tax.company_year(frappe._dict(company=C, fiscal_year='2027'))
        except frappe.ValidationError as error:
            assert 'kalenderåret 2026 eller 2027' in str(error)
        else:
            raise AssertionError('Partial year was accepted')
    finally:
        frappe.db.rollback(save_point='enk_2027_partial_year')
    frappe.db.savepoint('enk_2027_future_asset')
    try:
        future = frappe.copy_doc(facts)
        future.pools[0].asset = asset_name
        frappe.db.set_value('Asset', asset_name, 'purchase_date', '2028-01-01')
        try:
            tax.validate(future)
        except frappe.ValidationError as error:
            assert 'anskaffet etter inntektsåret' in str(error), str(error)
        else:
            raise AssertionError('Post-year asset was accepted')
    finally:
        frappe.db.rollback(save_point='enk_2027_future_asset')
    frappe.db.savepoint('enk_2027_unknown_shielding')
    try:
        facts.shielding_choice = 'Not assessed'
        facts.shielding_amount = 0
        facts.save()
        unknown = tax.collect(C, '2027')
        assert unknown['person_income'] is None
        assert any('Skjermingsfradrag er ikke vurdert' in issue for issue in unknown['issues'])
    finally:
        frappe.db.rollback(save_point='enk_2027_unknown_shielding')
        facts.reload()


try:
    if sys.argv[1] == 'verify':
        record = frappe.get_doc('File', frappe.db.get_default(EVIDENCE))
        saved = json.loads(record.get_content())
        frappe.set_user(OWNER)
        assert check() == saved['basis']
        facts = frappe.get_doc(tax.FACTS, saved['basis']['document'])
        negative_cases(facts, frappe.db.get_value('Asset', {'company': C}))
        rows = frappe.get_list('GL Entry', filters={'company': C}, fields=['name', 'account', 'debit', 'credit', 'posting_date', 'voucher_type', 'voucher_no'], order_by='name', limit_page_length=0)
        assert json.loads(frappe.as_json(rows)) == saved['ledger']
        file = frappe.get_doc('File', saved['proof'])
        assert file.is_private and hashlib.sha256(Path(file.get_full_path()).read_bytes()).hexdigest() == saved['sha256']
        assert not frappe.get_meta(tax.FACTS).get_field('fiscal_year').default
        print('PASS restored 2027 native sources/GL/closing, tax88000/person86000, original evidence, no 2026 catalogue fallback and native CSV warning')
    else:
        for year in (2027, 2028):
            if not frappe.db.exists('Fiscal Year', str(year)):
                frappe.get_doc({'doctype': 'Fiscal Year', 'year': str(year), 'year_start_date': f'{year}-01-01', 'year_end_date': f'{year}-12-31'}).insert()
        user = frappe.get_doc({'doctype': 'User', 'email': OWNER, 'first_name': 'Synthetic 2027 owner', 'send_welcome_email': 0,
            'language': 'nb', 'roles': [{'role': r} for r in ('Accounts Manager', 'Accounts User', 'Sales Manager', 'Purchase Manager', 'Stock Manager', 'Stock User')]}).insert()
        update_password(OWNER, 'Synthetic-2027-owner-only!')
        c = frappe.get_doc({'doctype': 'Company', 'company_name': C, 'abbr': 'E27', 'country': 'Norway', 'default_currency': 'NOK',
            'enable_perpetual_inventory': 0, 'create_chart_of_accounts_based_on': 'Standard Template', vat.STATUS: 'Not registered'}).insert()
        a = {r.account_number: r.name for r in frappe.get_all('Account', filters={'company': C}, fields=['name', 'account_number'])}
        accumulated = frappe.get_doc({'doctype': 'Account', 'company': C, 'account_number': '1299', 'account_name': 'Synthetic 2027 accumulated depreciation',
            'account_type': 'Accumulated Depreciation', 'parent_account': frappe.get_cached_value('Account', a['1250'], 'parent_account')}).insert()
        c.accumulated_depreciation_account = accumulated.name
        c.depreciation_expense_account = a['6017']
        c.depreciation_cost_center = c.cost_center
        c.save()
        category = frappe.get_doc({'doctype': 'Asset Category', 'asset_category_name': 'Synthetic 2027 office machines', 'accounts': [dict(
            company_name=C, fixed_asset_account=a['1250'], accumulated_depreciation_account=accumulated.name, depreciation_expense_account=a['6017'])]}).insert()
        item = frappe.get_doc({'doctype': 'Item', 'item_code': 'RUNTIME-ENK-2027-ASSET', 'item_name': 'Synthetic 2027 machine',
            'item_group': 'Products', 'stock_uom': 'Nos', 'is_stock_item': 0, 'is_fixed_asset': 1, 'asset_category': category.name}).insert()
        location = frappe.get_doc({'doctype': 'Location', 'location_name': 'Synthetic 2027 location'}).insert()
        service = frappe.get_doc({'doctype': 'Item', 'item_code': 'RUNTIME-ENK-2027-SERVICE', 'item_name': 'Synthetic 2027 service',
            'item_group': 'Services', 'stock_uom': 'Nos', 'is_stock_item': 0,
            'item_defaults': [dict(company=C, income_account=a['3020'], expense_account=a['4500'])]}).insert()
        customer = frappe.get_doc({'doctype': 'Customer', 'customer_name': 'Synthetic 2027 customer', 'customer_type': 'Company',
            'customer_group': 'Commercial', 'territory': 'Norway'}).insert()
        supplier = frappe.get_doc({'doctype': 'Supplier', 'supplier_name': 'Synthetic 2027 supplier', 'supplier_type': 'Company', 'supplier_group': 'Services'}).insert()
        account = frappe.get_doc('Account', a['3020'])
        for year in (2026, 2027):
            account.append(enk_catalog.MAPPING, dict(year=year, category='salgsinntekt', code='3000'))
        account.save()
        frappe.get_doc({'doctype': 'User Permission', 'user': OWNER, 'allow': 'Company', 'for_value': C, 'apply_to_all_doctypes': 1}).insert()
        frappe.set_user(OWNER)

        def journal(day, lines, **extra):
            doc = frappe.get_doc({'doctype': 'Journal Entry', 'company': C, 'posting_date': day, 'user_remark': 'Synthetic 2027 source',
                'accounts': [dict(account=a[code], debit_in_account_currency=max(amount, 0), credit_in_account_currency=max(-amount, 0),
                    cost_center=c.cost_center, **fields) for code, amount, fields in lines], **extra}).insert()
            doc.submit()
            return doc

        # Prior-year income must not become this year's income or acquisition.
        journal('2026-12-28', [('1920', 5000, {}), ('3020', -5000, {})])
        prior_closing = frappe.get_doc({'doctype': 'Period Closing Voucher', 'company': C, 'fiscal_year': '2026',
            'transaction_date': '2026-12-31', 'period_start_date': '2026-01-01', 'period_end_date': '2026-12-31',
            'closing_account_head': a['2050'], 'remarks': 'Synthetic prior-year closing'}).insert()
        prior_closing.submit()
        journal('2027-01-03', [('1250', 100000, {EFFECT: 'New tax basis'}), ('1920', -100000, {})])
        # Ordinary invoice/return/payment APIs supply the year's actual result;
        # the documented existing-asset journal remains its separate source.
        base = dict(company=C, posting_date='2027-02-01', set_posting_time=1, due_date='2027-12-31', currency='NOK', conversion_rate=1,
            disable_rounded_total=1, cost_center=c.cost_center)
        sale = frappe.get_doc(dict(base, doctype='Sales Invoice', customer=customer.name,
            items=[dict(item_code=service.name, qty=1, rate=150000)])).insert()
        sale.submit()
        purchase = frappe.get_doc(dict(base, doctype='Purchase Invoice', supplier=supplier.name,
            bill_no='SYNTHETIC-2027-PURCHASE', bill_date='2027-02-01', items=[dict(item_code=service.name, qty=1, rate=3000)])).insert()
        purchase.submit()
        for original, rate in ((sale, 30000), (purchase, 1000)):
            credit = make_return_doc(original.doctype, original.name)
            credit.posting_date = '2027-02-02'
            credit.set_posting_time = 1
            credit.update_outstanding_for_self = 0
            credit.items[0].qty = -1
            credit.items[0].rate = rate
            if original.doctype == 'Purchase Invoice':
                credit.bill_date = credit.posting_date
                credit.bill_no = 'SYNTHETIC-2027-PURCHASE-CREDIT'
            credit.insert()
            credit.submit()
            payment = get_payment_entry(original.doctype, original.name, bank_account=a['1920'])
            payment.posting_date = '2027-02-03'
            payment.reference_date = payment.posting_date
            payment.reference_no = 'SYNTHETIC-2027-PAYMENT'
            payment.insert()
            payment.submit()
        # Existing-asset entry is the native alternative for an already documented
        # acquisition. Its journal is the ordinary source of tax acquisition.
        asset = frappe.get_doc({'doctype': 'Asset', 'company': C, 'item_code': item.name, 'asset_name': 'Synthetic 2027 acquired machine',
            'asset_category': category.name, 'location': location.name, 'is_existing_asset': 1, 'purchase_date': '2027-01-03',
            'available_for_use_date': '2027-01-03', 'gross_purchase_amount': 100000, 'net_purchase_amount': 100000, 'calculate_depreciation': 1,
            'finance_books': [dict(depreciation_method='Manual', total_number_of_depreciations=5, frequency_of_depreciation=12,
                depreciation_start_date='2027-12-10', expected_value_after_useful_life=0)]}).insert()
        # Native manual book plan, as in the existing 2026 qualification.
        # Do not replace the core's straight-line/prorata calculation.
        draft_schedule = frappe.get_doc('Asset Depreciation Schedule', frappe.db.get_value(
            'Asset Depreciation Schedule', {'asset': asset.name, 'status': 'Draft'}))
        draft_schedule.set('depreciation_schedule', [])
        for offset in range(5):
            draft_schedule.append('depreciation_schedule', dict(schedule_date=f'{2027+offset}-12-10',
                depreciation_amount=20000, accumulated_depreciation_amount=20000*(offset+1)))
        draft_schedule.save()
        asset.submit()
        schedule = frappe.db.get_value('Asset Depreciation Schedule', {'asset': asset.name, 'status': 'Active'})
        make_depreciation_entry(schedule, date='2027-12-10')
        facts = frappe.get_doc({'doctype': tax.FACTS, 'company': C, 'fiscal_year': '2027', 'pools': [dict(saldo_group='a', asset_account=a['1250'],
            opening_balance=0, opening_reference='Synthetic documented zero opening tax balance for new 2027 machine', use_maximum=1)],
            'person_enabled': 1, 'person_reference': 'Synthetic documented 2027 person-income basis', 'shielding_choice': 'Documented amount',
            'shielding_amount': 2000, 'capital_return_base_gross': 100000, 'shielding_base_net': 70000}).insert()
        negative_cases(facts, asset.name)
        before = check()
        closing = frappe.get_doc({'doctype': 'Period Closing Voucher', 'company': C, 'fiscal_year': '2027', 'transaction_date': '2027-12-31',
            'period_start_date': '2027-01-01', 'period_end_date': '2027-12-31', 'closing_account_head': a['2050'],
            'remarks': 'Synthetic native 2027 closing'}).insert()
        closing.submit()
        assert frappe.get_doc('Period Closing Voucher', closing.name).gle_processing_status == 'Completed'
        after = check()
        assert before['book_profit'] == after['book_profit'] and before['pools'] == after['pools']
        trial = tax.native_report('Trial Balance', frappe._dict(company=C, fiscal_year='2028'), '2028-01-01', '2028-12-31')
        equity = next(r for r in trial['result'] if r and r.get('account') == a['2050'])
        assert D(str(equity['opening_credit'])) == 103000, equity
        data = frappe.as_json(after).encode()
        proof = save_file('synthetic-enk-2027.json', data, tax.FACTS, facts.name, is_private=1)
        rows = frappe.get_list('GL Entry', filters={'company': C}, fields=['name', 'account', 'debit', 'credit', 'posting_date', 'voucher_type', 'voucher_no'], order_by='name', limit_page_length=0)
        evidence = save_file('synthetic-enk-2027-evidence.json', frappe.as_json(dict(basis=after, ledger=rows,
            proof=proof.name, sha256=hashlib.sha256(data).hexdigest())).encode(), tax.FACTS, facts.name, is_private=1)
        frappe.set_user('Administrator')
        frappe.db.set_default(EVIDENCE, evidence.name)
        frappe.db.commit()
        print('PASS 2027 native invoices/credits/payments and source dates, depreciation20000/tax30000, result88000/person86000, PCV98000/2028 opening103000, explicit missing catalogue and native CSV warning')
finally:
    frappe.db.rollback()
    frappe.destroy()
