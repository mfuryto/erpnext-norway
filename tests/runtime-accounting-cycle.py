"""One native owner cycle reconciled to VAT, SAF-T and ENK; exported restore.

Reuses runtime-core-accounting.py's invoices, returns, payments and bank matches.
No separate accounting model or product workflow is introduced.
"""
import hashlib
import json
import os
import sys
from decimal import Decimal
from pathlib import Path

import frappe
from lxml import etree

os.chdir('/home/frappe/frappe-bench/sites')
frappe.init(site='accounting', sites_path='/home/frappe/frappe-bench/sites')
frappe.connect()
frappe.local.lang = 'nb'
from frappe.utils.file_manager import save_file
from erpnext_norway import enk_tax, enk_catalog, saft, saft_builder, vat
from erpnext_norway.erpnext_norway.report.norsk_mva_spesifikasjon.norsk_mva_spesifikasjon import collect

COMPANY = 'Runtime Integrated Example'
OWNER = 'runtime-integrated@example.invalid'
EVIDENCE = 'runtime_accounting_cycle'
NS = {'s': saft_builder.NS}


def check(closed=True):
    """Read the actual same-company sources under the ordinary owner's roles."""
    company = frappe.get_doc('Company', COMPANY)
    assert company.get(vat.STATUS) == 'Not registered'
    assert 'System Manager' not in frappe.get_roles()
    ledger = frappe.get_list('GL Entry', filters={'company': COMPANY}, fields=[
        'name', 'account', 'debit', 'credit', 'voucher_type', 'voucher_no', 'posting_date',
        'is_cancelled'], order_by='name', limit_page_length=0)
    assert ledger and not any(row.is_cancelled for row in ledger)
    amounts = {}
    for row in ledger:
        if row.voucher_type == 'Period Closing Voucher':
            continue
        number = frappe.get_cached_value('Account', row.account, 'account_number')
        amounts[number] = amounts.get(number, Decimal(0)) + Decimal(str(row.debit)) - Decimal(str(row.credit))
    for number, expected in {'1500': 0, '2400': 0, '1920': 275, '3020': -800,
                             '4500': 375, '8050': -50, '2070': 200}.items():
        assert amounts[number] == expected, (number, amounts[number])
    assert sum(amounts.values()) == 0
    closings = frappe.get_list('Period Closing Voucher', filters={'company': COMPANY, 'docstatus': 1},
        fields=['name', 'gle_processing_status'])
    assert len(closings) == int(closed)
    assert all(row.gle_processing_status == 'Completed' for row in closings)
    assert not any(value for code, value in amounts.items() if code.startswith(('270', '271')))
    documents = []
    for doctype in ('Sales Invoice', 'Purchase Invoice'):
        invoices = frappe.get_list(doctype, filters={'company': COMPANY},
            fields=['name', 'docstatus', 'grand_total', 'is_return', 'return_against', 'outstanding_amount'],
            order_by='name', limit_page_length=0)
        assert len(invoices) == 2 and all(row.docstatus == 1 for row in invoices)
        original = next(row for row in invoices if not row.is_return)
        credit = next(row for row in invoices if row.is_return)
        assert credit.return_against == original.name and original.outstanding_amount == 0
        documents.append({'doctype': doctype, 'rows': invoices})
    bank = frappe.get_list('Bank Transaction', filters={'company': COMPANY},
        fields=['name', 'docstatus', 'deposit', 'withdrawal', 'unallocated_amount'],
        order_by='name', limit_page_length=0)
    assert len(bank) == 4 and all(row.docstatus == 1 and row.unallocated_amount == 0 for row in bank)
    assert sum(Decimal(str(row.deposit)) - Decimal(str(row.withdrawal)) for row in bank) == 275
    matches = {row.name: frappe.get_doc('Bank Transaction', row.name).as_dict()['payment_entries'] for row in bank}
    assert all(len(rows) == 1 and rows[0]['payment_document'] in ('Payment Entry', 'Journal Entry')
               for rows in matches.values())
    vat_rows = collect({'company': COMPANY, 'from_date': '2026-01-01', 'to_date': '2026-12-31'})
    assert vat_rows and not any(row['output_vat'] or row['input_vat'] or row['net_vat'] for row in vat_rows)
    basis = enk_tax.collect(COMPANY, '2026')
    assert basis['book_profit'] == basis['tax_profit'] == Decimal('475.00')
    # Native owner-tax withdrawal stays outside the annual P&L and tax costs.
    assert any(row['account'] in amounts_by_name(ledger, '2070') for row in basis['annual_accounts'])
    data = saft.build(COMPANY, '2026-01-01', '2026-12-31')
    saft_builder.validate_saf_t(data)
    root = etree.fromstring(data)
    assert set(root.xpath('.//s:Line/s:RecordID/text()', namespaces=NS)) == {row.name for row in ledger}
    for row in ledger:
        for side in ('debit', 'credit'):
            values = root.xpath('.//s:Line[s:RecordID="' + row.name + '"]/s:'
                + side.title() + 'Amount/s:Amount/text()', namespaces=NS)
            assert sum(map(Decimal, values), Decimal(0)) == saft_builder._money(row[side])
    if closed:
        assert root.xpath('.//s:Account[s:AccountID="2050"]/s:ClosingCreditBalance/text()', namespaces=NS) == ['475.00']
    for side in ('debit', 'credit'):
        assert Decimal(root.xpath('string(.//s:Total' + side.title() + ')', namespaces=NS)) == sum(
            (saft_builder._money(row[side]) for row in ledger), Decimal(0))
    return data, json.loads(frappe.as_json(dict(ledger=ledger, documents=documents,
        bank=bank, matches=matches, vat=vat_rows, book_profit=basis['book_profit'], tax_profit=basis['tax_profit'])))


def amounts_by_name(ledger, number):
    return {row.account for row in ledger if frappe.get_cached_value('Account', row.account, 'account_number') == number}


try:
    if sys.argv[1] == 'seed':
        frappe.set_user('Administrator')
        company = frappe.get_doc('Company', COMPANY)
        company.tax_id = '999999987'
        company.phone_no = '90000000'
        company.save()
        bank = frappe.get_doc('Bank Account', frappe.db.get_value('Bank Account', {'company': COMPANY}))
        bank.bank_account_no = '00000000000'  # Synthetic master data, never a payment destination.
        bank.save()
        frappe.set_user(OWNER)
        # Owner withdrawals need an explicit classification; the standard chart
        # does not guess the enterprise's year-end positive/negative equity.
        owner_account = frappe.get_doc('Account', frappe.db.get_value('Account',
            {'company': COMPANY, 'account_number': '2070'}))
        for mapping in (saft.MAPPING, enk_catalog.MAPPING):
            owner_account.append(mapping, {'year': 2026, 'category': 'egenkapital', 'code': '2050'})
        owner_account.save()
        frappe.get_doc({'doctype': enk_tax.FACTS, 'company': COMPANY, 'fiscal_year': '2026'}).insert()
        check(closed=False)
        closing_account = frappe.db.get_value('Account', {'company': COMPANY, 'account_number': '2050'})
        closing = frappe.get_doc({'doctype': 'Period Closing Voucher', 'company': COMPANY,
            'fiscal_year': '2026', 'closing_account_head': closing_account,
            'transaction_date': '2026-12-31', 'period_start_date': '2026-01-01',
            'period_end_date': '2026-12-31', 'remarks': 'Synthetic integrated annual closing'}).insert()
        closing.submit()
        data, evidence = check()
        file = save_file('synthetic-accounting-cycle.xml', data, 'Company', COMPANY, is_private=1)
        evidence.update(xml=file.name, sha256=hashlib.sha256(data).hexdigest())
        record = save_file('synthetic-accounting-cycle.json', frappe.as_json(evidence).encode(),
            'Company', COMPANY, is_private=1)
        frappe.db.set_default(EVIDENCE, record.name)
        frappe.db.commit()
        print('PASS single native owner cycle: sale/purchase/credits, settled parties, four bank matches, VAT0, ENK475, bank275, native closing475 and exact SAF-T GL')
    else:
        frappe.set_user('Administrator')
        record = frappe.get_doc('File', frappe.db.get_default(EVIDENCE))
        evidence = json.loads(record.get_content())
        frappe.set_user(OWNER)
        _, actual = check()
        assert actual == {key: value for key, value in evidence.items() if key not in ('xml', 'sha256')}
        file = frappe.get_doc('File', evidence['xml'])
        assert record.is_private and file.is_private
        assert hashlib.sha256(Path(file.get_full_path()).read_bytes()).hexdigest() == evidence['sha256']
        print('PASS restored single owner cycle: exact source/GL/bank matches, VAT0, ENK475, native closing475 and private SAF-T original')
finally:
    frappe.db.rollback()
    frappe.destroy()
