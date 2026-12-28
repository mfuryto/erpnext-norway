"""Native cross-border invoices/credits, standard EDI identity and preserved PDFs."""
import base64, hashlib, io, json, os, sys
from pathlib import Path
from decimal import Decimal
from unittest.mock import patch

import frappe
from lxml import etree as ET
from pypdf import PdfReader
os.chdir('/home/frappe/frappe-bench/sites')
frappe.init(site='accounting', sites_path='/home/frappe/frappe-bench/sites'); frappe.connect()
from erpnext_norway import ehf, ehf_address as ids
from erpnext_norway.vat_catalog import CODE
from erpnext_norway.ehf_validation import validate
from erpnext.controllers.sales_and_purchase_return import make_return_doc
from erpnext.accounts.doctype.payment_entry.payment_entry import get_payment_entry
C='Runtime EHF Example'; OWNER='runtime-ehf@example.invalid'
NS={'cbc':ehf.CBC[1:-1], 'cac':ehf.CAC[1:-1]}
frappe.set_user(OWNER); frappe.local.lang='nb'; frappe.conf.host_name='http://frontend:8080'


def text(root,path): return root.findtext(path,namespaces=NS)


def original(doc):
    content=ehf.file_for(doc).get_content()
    return content.encode() if isinstance(content,str) else content


def check(row):
    doc=frappe.get_doc('Sales Invoice',row['name']);content=original(doc);validate(content)
    assert hashlib.sha256(content).hexdigest()==row['sha256']
    root=ET.fromstring(content)
    party=root.find('cac:AccountingCustomerParty/cac:Party',NS)
    assert text(root,'cbc:ID')==doc.name
    assert text(party,'cbc:EndpointID')==row['endpoint']
    assert party.find('cbc:EndpointID',NS).get('schemeID')==row['scheme']
    assert text(party,'cac:PostalAddress/cac:Country/cbc:IdentificationCode')==row['country']
    if row['country']=='HK': assert party.find('cac:PostalAddress/cbc:PostalZone',NS) is None
    assert party.find('cac:PartyLegalEntity/cbc:CompanyID',NS) is None
    assert text(root,'cac:TaxTotal/cac:TaxSubtotal/cac:TaxCategory/cbc:ID')==row['category']
    assert text(root,'cac:PaymentMeans/cac:PayeeFinancialAccount/cbc:ID').startswith('NO')
    assert text(root,'cac:PaymentMeans/cac:PayeeFinancialAccount/cac:FinancialInstitutionBranch/cbc:ID')=='SYNBNO22'
    if row['category']=='O':
        assert not root.findall('.//cac:PartyTaxScheme',NS)
    else:
        assert text(root,'cac:AccountingSupplierParty/cac:Party/cac:PartyTaxScheme/cbc:CompanyID')=='NO999999999MVA'
        if doc.tax_id: assert text(party,'cac:PartyTaxScheme/cbc:CompanyID')==doc.tax_id
    if row['category']=='G':
        assert text(root,'cac:TaxTotal/cac:TaxSubtotal/cac:TaxCategory/cbc:TaxExemptionReasonCode')=='VATEX-EU-G'
    assert Decimal(text(root,'cac:LegalMonetaryTotal/cbc:TaxInclusiveAmount'))==abs(ehf.money(doc.grand_total))
    if doc.is_return: assert text(root,'cac:BillingReference/cac:InvoiceDocumentReference/cbc:ID')==doc.return_against
    binary=root.find('cac:AdditionalDocumentReference/cac:Attachment/cbc:EmbeddedDocumentBinaryObject',NS)
    file=frappe.db.get_value('File',{'attached_to_doctype':doc.doctype,'attached_to_name':doc.name,
        'file_name':binary.get('filename'),'is_private':1})
    pdf=base64.b64decode(binary.text,validate=True)
    assert pdf==frappe.get_doc('File',file).get_content()
    assert doc.name in '\n'.join(p.extract_text() for p in PdfReader(io.BytesIO(pdf)).pages)


def rejected(action,phrase):
    frappe.db.savepoint('foreign_rejected')
    try: action()
    except (frappe.ValidationError,frappe.PermissionError) as e: assert phrase in str(e),str(e)
    else: raise AssertionError('Expected rejection: '+phrase)
    finally: frappe.db.rollback(save_point='foreign_rejected')


def ledger(name):
    return frappe.as_json(frappe.get_all('GL Entry',filters={'voucher_no':name,'company':C},
        fields=['name','account','debit','credit'],order_by='name'))


try:
    if sys.argv[1]=='verify':
        saved=frappe.get_doc('Common Code',{'code_list':ids.EAS,'common_code':'0007'})
        assert saved.title=='Synthetic retained EAS label' and saved.description=='Synthetic retained description'
        assert frappe.db.get_value('Code List',ids.EAS,'default_common_code')==saved.name
        assert not frappe.db.get_value('Custom DocPerm',{'parent':'Common Code','role':'Sales User','permlevel':0},'read')
        for row in json.loads(frappe.db.get_default('runtime_ehf_foreign_evidence')): check(row)
        for row in json.loads(frappe.db.get_default('runtime_ehf_foreign_files')):
            assert hashlib.sha256(Path(frappe.get_doc('File',row['name']).get_full_path()).read_bytes()).hexdigest()==row['sha256']
        assert int(frappe.db.get_single_value('Accounts Settings','allow_multi_currency_invoices_against_single_party_account') or 0)==int(
            frappe.db.get_default('runtime_ehf_foreign_multicurrency') or 0)
        print('PASS restored foreign EHF identities, currencies, VAT categories, IBAN and exact PDF/XML originals')
    else:
        # Exercise the core's explicit option for a NOK receivable account. The
        # app never changes this preference; restore the fixture's original.
        frappe.set_user('Administrator')
        settings=frappe.get_doc('Accounts Settings')
        old_multi=settings.allow_multi_currency_invoices_against_single_party_account
        settings.allow_multi_currency_invoices_against_single_party_account=1;settings.save()
        # Re-migration must respect existing code metadata and later role choices.
        code=frappe.get_doc('Common Code',{'code_list':ids.EAS,'common_code':'0007'})
        code.title='Synthetic retained EAS label';code.description='Synthetic retained description';code.save()
        code_list=frappe.get_doc('Code List',ids.EAS);code_list.default_common_code=code.name;code_list.save()
        from frappe.permissions import update_permission_property
        update_permission_property('Common Code','Sales User',0,'read',0)
        ids.configure()
        assert frappe.db.get_value('Common Code',code.name,'title')=='Synthetic retained EAS label'
        assert frappe.db.get_value('Code List',ids.EAS,'default_common_code')==code.name
        assert not frappe.db.get_value('Custom DocPerm',{'parent':'Common Code','role':'Sales User','permlevel':0},'read')
        frappe.set_user(OWNER)
        assert 'System Manager' not in frappe.get_roles()
        assert frappe.has_permission('Common Code','read') and not frappe.has_permission('Common Code','write')
        scheme=frappe.db.get_value('Common Code',{'code_list':ids.EAS,'common_code':'0007'})
        assert frappe.get_doc('Common Code',scheme).common_code=='0007'
        company=frappe.get_doc('Company',C)
        bank=frappe.get_doc('Bank Account',{'company':C,'is_default':1})
        supplier_address=frappe.db.get_value('Address',{'address_title':'Synthetic EHF Company'})
        cost_center=company.cost_center
        evidence=[]
        cases=[('Sweden','SE','0007','9999999999','SE999999999901','SEK',1.1),
            ('Denmark','DK','0184','99999999','DK99999999','DKK',1.5),
            ('Belgium','BE','0208',f'09999999{97-9999999%97:02d}',f'BE09999999{97-9999999%97:02d}','NOK',1),
            ('Netherlands','NL','0106','99999999','NL123456789B01','EUR',10),
            ('Germany','DE','0088','1234567890128','DE123456789','EUR',10),
            ('United Kingdom','GB','0088','1234567890128','','GBP',12),
            ('United States','US','0088','1234567890128','','USD',9),
            ('Hong Kong','HK','0088','1234567890128','','USD',9)]
        def create_customer(case):
            country,iso,code,endpoint,vat_id,currency,rate=case
            customer=frappe.get_doc({'doctype':'Customer','customer_name':'Synthetic foreign EHF '+country,
                'customer_type':'Company','customer_group':frappe.db.get_value('Customer Group',{'is_group':0}),
                'territory':frappe.db.get_value('Territory',{'is_group':0}), 'language':'en','tax_id':vat_id,
                ehf.CHANNEL:'EHF',ehf.REFERENCE:'TEST',ids.SCHEME:frappe.db.get_value('Common Code',
                    {'code_list':ids.EAS,'common_code':code}),ids.ADDRESS:endpoint}).insert()
            address=frappe.get_doc({'doctype':'Address','address_title':'Synthetic foreign EHF '+country,
                'address_type':'Billing','address_line1':'Synthetic test address 1','city':'Synthetic city',
                'pincode':'' if country=='Hong Kong' else '11111','country':country,
                'links':[{'link_doctype':'Customer','link_name':customer.name}]}).insert()
            return customer,address
        def invoice(case,customer,address,title='Eksport – fritatt MVA',date='2026-10-22',**extra):
            return frappe.get_doc({'doctype':'Sales Invoice','company':C,'customer':customer.name,
                'company_address':supplier_address,'customer_address':address.name,'company_bank_account':bank.name,
                'currency':case[5],'conversion_rate':case[6],'language':'en','posting_date':date,'set_posting_time':1,
                'due_date':'2026-11-22','disable_rounded_total':1,
                'items':[{'item_code':'RUNTIME-EHF-SERVICE','qty':2,'rate':125,'cost_center':cost_center,
                    'description':'Synthetic service; explicit Norwegian VAT treatment',
                    'item_tax_template':frappe.db.get_value('Item Tax Template',{'company':C,'title':title}) if title else None}],**extra})
        def submit(doc,case,category):
            if doc.is_new(): doc.insert()
            with patch('frappe.get_print',wraps=frappe.get_print) as render:
                doc.submit(); assert render.call_count==1
            row={'name':doc.name,'country':case[1],'scheme':case[2],'endpoint':case[3],
                'category':category,'sha256':hashlib.sha256(original(doc)).hexdigest()}
            check(row);evidence.append(row);return doc
        for index,case in enumerate(cases):
            customer,address=create_customer(case)
            if index==0:
                nonregistered=submit(invoice(case,customer,address,title=None,date='2026-10-20',language='nb'),case,'O')
                credit=make_return_doc('Sales Invoice',nonregistered.name);credit.posting_date='2026-10-23';credit.set_posting_time=1
                submit(credit,case,'O')
                missing=invoice(case,customer,address).insert()
                endpoint=customer.get(ids.ADDRESS);customer.set(ids.ADDRESS,'');customer.save()
                rejected(missing.submit,'registrerte elektroniske adresseskjema')
                missing.reload();assert missing.docstatus==0 and ehf.file_for(missing) is None
                customer.set(ids.ADDRESS,endpoint);customer.save()
                wrong=frappe.get_doc('Common Code',{'common_code':'KGM'})
                saved=customer.get(ids.SCHEME);customer.set(ids.SCHEME,wrong.name);customer.save()
                rejected(missing.submit,'EAS-kodeliste')
                customer.set(ids.SCHEME,saved);customer.save()
                # Foreign address never changes an explicitly selected native VAT treatment.
                taxable=submit(invoice(case,customer,address,title='MVA 25 % – varelinjer'),case,'S')
                assert taxable.items[0].get(CODE)=='3' and taxable.total_taxes_and_charges==62.5
                taxable_credit=make_return_doc('Sales Invoice',taxable.name)
                taxable_credit.posting_date='2026-10-23';taxable_credit.set_posting_time=1
                submit(taxable_credit,case,'S')
            sale=submit(invoice(case,customer,address),case,'G')
            assert sale.items[0].get(CODE)=='52' and sale.total_taxes_and_charges==0
            if index==0:
                before=original(sale)
                payment=get_payment_entry('Sales Invoice',sale.name,bank_account=bank.account,party_amount=110)
                payment.reference_no='SYNTHETIC-FOREIGN-EHF';payment.reference_date=payment.posting_date='2026-10-23'
                payment.insert();payment.submit();sale.reload()
                root=ET.fromstring(ehf.xml(sale)[0])
                assert text(root,'cac:LegalMonetaryTotal/cbc:PayableAmount')=='150.00'
                assert original(sale)==before
            credit=make_return_doc('Sales Invoice',sale.name)
            credit.posting_date='2026-10-24';credit.set_posting_time=1
            if index==0: credit.items[0].qty=-1
            submit(credit,case,'G')
            assert credit.items[0].get(CODE)=='52'
            before=ledger(sale.name)
            check(evidence[-1])
            assert ledger(sale.name)==before
        from erpnext_norway.erpnext_norway.report.norsk_mva_spesifikasjon.norsk_mva_spesifikasjon import collect
        names=[r['name'] for r in evidence]
        rows=[r for r in collect({'company':C,'from_date':'2026-10-01','to_date':'2026-10-31'}) if r['voucher'] in names and r['vat_code']=='52']
        assert abs(sum(r['base_amount'] for r in rows)-137.5)<0.001,rows
        files=frappe.get_all('File',filters={'attached_to_doctype':'Sales Invoice','attached_to_name':['in',names],'is_private':1},pluck='name')
        frappe.db.set_default('runtime_ehf_foreign_files',frappe.as_json([{'name':n,'sha256':hashlib.sha256(
            Path(frappe.get_doc('File',n).get_full_path()).read_bytes()).hexdigest()} for n in files]))
        frappe.set_user('Administrator');settings.reload()
        settings.allow_multi_currency_invoices_against_single_party_account=old_multi;settings.save()
        frappe.db.set_default('runtime_ehf_foreign_multicurrency',old_multi)
        frappe.set_user(OWNER)
        frappe.db.set_default('runtime_ehf_foreign_evidence',frappe.as_json(evidence));frappe.db.commit()
        print('PASS native foreign EHF invoice/credit SE/DK/BE/NL/DE/GB/US/HK, explicit EAS, NOK/SEK/DKK/EUR/GBP/USD, O/S/G and code52 VAT basis, partial FX payment/credit, IBAN, optional foreign postcode, exact PDF/XML and ordinary-owner permissions')
finally: frappe.db.rollback();frappe.destroy()
