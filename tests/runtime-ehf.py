"""Synthetic native EHF invoices/credits, strict official validation and restore."""
import base64,hashlib,io,json,os,sys
from copy import deepcopy
from pathlib import Path
from decimal import Decimal
import frappe
from lxml import etree as ET
from pypdf import PdfReader, PdfWriter
from unittest.mock import patch
os.chdir('/home/frappe/frappe-bench/sites')
frappe.init(site='accounting',sites_path='/home/frappe/frappe-bench/sites');frappe.connect()
frappe.set_user('Administrator');frappe.local.lang='nb';frappe.conf.host_name='http://frontend:8080'
from erpnext_norway import ehf,vat
from erpnext_norway.ehf_validation import validate
from erpnext.controllers.sales_and_purchase_return import make_return_doc
from erpnext.accounts.doctype.payment_entry.payment_entry import get_payment_entry
C='Runtime EHF Example';OWNER='runtime-ehf@example.invalid'
NS={'cbc':ehf.CBC[1:-1],'cac':ehf.CAC[1:-1]}


def parsed(doc):
    f=ehf.file_for(doc);assert f and f.is_private
    content=Path(f.get_full_path()).read_bytes();validate(content)
    root=ET.fromstring(content)
    binaries=root.findall('cac:AdditionalDocumentReference/cac:Attachment/cbc:EmbeddedDocumentBinaryObject',NS)
    assert len(binaries)==1
    binary=binaries[0];assert binary.get('mimeCode')=='application/pdf'
    pdf=base64.b64decode(binary.text,validate=True)
    originals=frappe.get_all('File',filters={'attached_to_doctype':doc.doctype,
        'attached_to_name':doc.name,'file_name':binary.get('filename'),'is_private':1},pluck='name')
    assert len(originals)==1
    assert pdf==frappe.get_doc('File',originals[0]).get_content()
    text='\n'.join(page.extract_text() for page in PdfReader(io.BytesIO(pdf)).pages)
    english=doc.language=='en'
    heading=('Credit Note' if doc.is_return else 'Sales Invoice') if english else ('Kreditnota' if doc.is_return else 'Salgsfaktura')
    assert doc.name in text and heading in text,text
    assert ('Description' if english else 'Beskrivelse') in text,text
    assert ('Beskrivelse' if english else 'Description') not in text,text
    if doc.is_return: assert doc.return_against in text,text
    assert value(root,'cac:PaymentMeans/cac:PayeeFinancialAccount/cbc:ID')=='12345678903'
    return root,f,content


def value(root,path):return root.findtext(path,namespaces=NS)


def rejected(action,phrase):
    frappe.db.savepoint('ehf_rejected')
    try:action()
    except (frappe.ValidationError,frappe.PermissionError) as e:assert phrase in str(e),str(e)
    else:raise AssertionError('EHF should have been rejected: '+phrase)
    finally:frappe.db.rollback(save_point='ehf_rejected')


def ledger():
    return frappe.as_json(frappe.get_all('GL Entry',filters={'company':C},
        fields=['name','account','debit','credit','voucher_no'],order_by='name'))

try:
    if sys.argv[1]=='verify':
        evidence=json.loads(frappe.db.get_default('runtime_ehf_evidence'))
        frappe.set_user(OWNER)
        for row in evidence:
            doc=frappe.get_doc('Sales Invoice',row['name']);root,file,content=parsed(doc)
            assert hashlib.sha256(content).hexdigest()==row['sha256']
            assert value(root,'cbc:ID')==doc.name
        for row in json.loads(frappe.db.get_default('runtime_ehf_files')):
            assert hashlib.sha256(Path(frappe.get_doc('File',row['name']).get_full_path()).read_bytes()).hexdigest()==row['sha256']
        print('PASS EHF private XML/PDF originals, embedded PDF bytes/language and official validation after exported restore/migration')
    else:
        company=frappe.get_doc({'doctype':'Company','company_name':C,'abbr':'EHF','country':'Norway','default_currency':'NOK',
            'tax_id':'999999999','enable_perpetual_inventory':0,'create_chart_of_accounts_based_on':'Standard Template',
            vat.STATUS:'Not registered'}).insert()
        a={r.account_number:r.name for r in frappe.get_all('Account',filters={'company':C},fields=['name','account_number'])}
        customer=frappe.get_doc({'doctype':'Customer','customer_name':'Synthetic EHF Buyer','customer_type':'Company',
            'customer_group':frappe.db.get_value('Customer Group',{'is_group':0}),'territory':frappe.db.get_value('Territory',{'is_group':0}),'tax_id':'999999980',
            ehf.CHANNEL:'EHF',ehf.REFERENCE:'Buyer routing reference'}).insert()
        addresses=[]
        for dt,name in [('Company',C),('Customer',customer.name)]:
            addresses.append(frappe.get_doc({'doctype':'Address','address_title':'Synthetic EHF '+dt,'address_type':'Billing',
                'address_line1':'Synthetic test address 1','city':'Oslo','pincode':'0150','country':'Norway',
                'is_your_company_address':dt=='Company','links':[{'link_doctype':dt,'link_name':name}]}).insert().name)
        bank=frappe.get_doc({'doctype':'Bank','bank_name':'Synthetic EHF Bank','swift_number':'SYNBNO22'}).insert()
        bban='12345678903'
        iban=f"NO{98-int(bban+'232400')%97:02d}{bban}"
        bank_account=frappe.get_doc({'doctype':'Bank Account','account_name':'Synthetic EHF settlement','bank':bank.name,
            'is_company_account':1,'is_default':1,'company':C,'account':a['1920'],
            'bank_account_no':bban,'iban':iban}).insert()
        eur_account=frappe.get_doc({'doctype':'Account','account_name':'Synthetic EHF EUR receivable',
            'parent_account':frappe.db.get_value('Account',a['1500'],'parent_account'),'company':C,
            'account_type':'Receivable','account_currency':'EUR'}).insert()
        eur_customer=frappe.get_doc({'doctype':'Customer','customer_name':'Synthetic EHF EUR buyer','customer_type':'Company',
            'customer_group':frappe.db.get_value('Customer Group',{'is_group':0}),'territory':frappe.db.get_value('Territory',{'is_group':0}),
            'tax_id':'999999980','default_currency':'EUR',ehf.CHANNEL:'EHF',ehf.REFERENCE:'Buyer routing reference',
            'accounts':[{'company':C,'account':eur_account.name}]}).insert()
        address=frappe.get_doc('Address',addresses[1]);address.append('links',{'link_doctype':'Customer','link_name':eur_customer.name});address.save()
        item=frappe.get_doc({'doctype':'Item','item_code':'RUNTIME-EHF-SERVICE','item_name':'Synthetic EHF service',
            'item_group':'Services','stock_uom':'Nos','is_stock_item':0,'item_defaults':[{'company':C,'income_account':a['3020']}]}).insert()
        user=frappe.get_doc({'doctype':'User','email':OWNER,'first_name':'Synthetic EHF owner','language':'nb','send_welcome_email':0,
            'roles':[{'role':role} for role in ['Accounts Manager','Sales Manager','Stock Manager','Sales Master Manager']]}).insert()
        from frappe.utils.password import update_password
        update_password(OWNER,'Synthetic-ehf-owner-only-2026!')
        frappe.get_doc({'doctype':'User Permission','user':OWNER,'allow':'Company','for_value':C,'apply_to_all_doctypes':1}).insert()
        frappe.defaults.set_user_default('company',C,user=OWNER)
        uri='urn:peppol:id:codelist:UNECERec20'
        if not frappe.db.exists('Code List',uri):
            frappe.get_doc({'doctype':'Code List','name':uri,'title':'UNECE Recommendation 20','canonical_uri':uri}).insert()
        if not frappe.db.exists('UOM','Kg'):frappe.get_doc({'doctype':'UOM','uom_name':'Kg'}).insert()
        from erpnext.edi.doctype.code_list.code_list import get_codes_for
        if not get_codes_for(uri,'UOM','Kg'):
            frappe.get_doc({'doctype':'Common Code','code_list':uri,'title':'Kilogram','common_code':'KGM',
                'applies_to':[{'link_doctype':'UOM','link_name':'Kg'}]}).insert()
        frappe.set_user(OWNER);assert 'System Manager' not in frappe.get_roles()
        evidence=[]
        def invoice(titles=(None,),**extra):
            return frappe.get_doc({'doctype':'Sales Invoice','company':C,'customer':customer.name,'currency':'NOK','conversion_rate':1,
                'posting_date':'2026-10-20','set_posting_time':1,'due_date':'2026-11-20','disable_rounded_total':1,'language':'nb',
                'company_address':addresses[0],'customer_address':addresses[1],'company_bank_account':bank_account.name,
                'po_no':'ACTUAL-PURCHASE-ORDER','items':[{'item_code':item.name,'qty':1,'rate':1000,'cost_center':company.cost_center,
                    'item_tax_template':frappe.db.get_value('Item Tax Template',{'company':C,'title':t}) if t else None} for t in titles],**extra})
        def submit(doc):
            doc.insert()
            with patch('frappe.get_print',wraps=frappe.get_print) as render:
                doc.submit()
                assert render.call_count==1, 'EHF must not render a second PDF'
            root,file,content=parsed(doc)
            assert value(root,'cbc:ID')==doc.name
            assert value(root,'cbc:BuyerReference')=='Buyer routing reference'
            assert value(root,'cac:OrderReference/cbc:ID')=='ACTUAL-PURCHASE-ORDER'
            assert value(root,'cac:AccountingSupplierParty/cac:Party/cbc:EndpointID')=='999999999'
            assert value(root,'cac:AccountingCustomerParty/cac:Party/cbc:EndpointID')=='999999980'
            assert Decimal(value(root,'cac:LegalMonetaryTotal/cbc:TaxInclusiveAmount'))==abs(ehf.money(doc.grand_total))
            before=ledger();parsed(doc);assert ledger()==before
            evidence.append({'name':doc.name,'sha256':hashlib.sha256(content).hexdigest()})
            return doc
        nonregistered=submit(invoice())
        # Reusing a submitted document cannot render a replacement or guess an
        # uploaded PDF. Only the exact original from the submission hook is used.
        reloaded=frappe.get_doc('Sales Invoice',nonregistered.name)
        with patch('frappe.get_print',side_effect=AssertionError('Original regenerated')):
            rejected(lambda:ehf.preserve(reloaded),'PDF-originalen mangler')
        assert parsed(reloaded)[2]==parsed(nonregistered)[2]
        assert value(parsed(nonregistered)[0],'cac:TaxTotal/cac:TaxSubtotal/cac:TaxCategory/cbc:ID')=='O'
        standard=invoice(**{ehf.CHANNEL:'Standard'}).insert();standard.submit();assert ehf.file_for(standard) is None
        # A pre-existing upload with the generated name must not become the PDF
        # sent to the customer (including native collision/hashed file names).
        from frappe.utils.file_manager import save_file
        collision=invoice().insert()
        writer=PdfWriter();writer.add_blank_page(width=72,height=72)
        unrelated=io.BytesIO();writer.write(unrelated)
        upload=save_file(collision.name+'-nb.pdf',unrelated.getvalue(),
            collision.doctype,collision.name,is_private=1)
        collision.submit();collision_root,_,_=parsed(collision)
        attached=collision_root.find('cac:AdditionalDocumentReference/cac:Attachment/cbc:EmbeddedDocumentBinaryObject',NS)
        assert base64.b64decode(attached.text)!=upload.get_content()
        evidence.append({'name':collision.name,'sha256':hashlib.sha256(parsed(collision)[2]).hexdigest()})
        company.reload();company.set(vat.STATUS,'Registered');company.set(vat.FROM,'2026-10-21');company.save()
        # Historical nonregistered XML is retained across registration.
        assert hashlib.sha256(parsed(nonregistered)[2]).hexdigest()==evidence[0]['sha256']
        nonregistered_credit=make_return_doc('Sales Invoice',nonregistered.name)
        nonregistered_credit.posting_date='2026-10-23';nonregistered_credit.set_posting_time=1
        nonregistered_credit.insert();nonregistered_credit.submit();nr_root,nr_file,nr_content=parsed(nonregistered_credit)
        assert value(nr_root,'cac:TaxTotal/cac:TaxSubtotal/cac:TaxCategory/cbc:ID')=='O'
        evidence.append({'name':nonregistered_credit.name,'sha256':hashlib.sha256(nr_content).hexdigest()})
        # Use the customer's native billing country, independently of language,
        # currency or territory. Probe only the bank choice for foreign parties;
        # the existing foreign EHF qualification guard must remain in force.
        foreign_address=frappe.get_doc({'doctype':'Address','address_title':'Synthetic foreign billing',
            'address_type':'Billing','address_line1':'Synthetic address 2','city':'Stockholm',
            'pincode':'11122','country':'Sweden','links':[{'link_doctype':'Customer','link_name':customer.name}]}).insert()
        def payment_account(doc):
            generator=ehf.NorwegianGenerator(doc,'999999999','999999980')
            generator.root=ET.Element('PaymentProbe');generator._add_payment_means()
            return value(generator.root,'cac:PaymentMeans/cac:PayeeFinancialAccount/cbc:ID')
        for doc in (nonregistered,nonregistered_credit):
            domestic=deepcopy(doc);domestic.language='en';domestic.currency='EUR'
            foreign=deepcopy(doc);foreign.customer_address=foreign_address.name
            assert payment_account(domestic)==bban
            assert payment_account(foreign)==iban
            rejected(lambda:ehf.xml(foreign),'registrerte elektroniske adresseskjema')
        bank_account.bank_account_no='';bank_account.save()
        assert payment_account(domestic)==iban  # Valid domestic fallback.
        bank_account.bank_account_no=bban;bank_account.iban='';bank_account.save()
        assert payment_account(domestic)==bban
        rejected(lambda:payment_account(foreign),'Oppgi IBAN på foretakets betalingskonto')
        bank_account.bank_account_no='';bank_account.save()
        rejected(lambda:payment_account(domestic),'IBAN eller bankkontonummer')
        bank_account.bank_account_no=bban;bank_account.iban=iban;bank_account.save()
        assert parsed(nonregistered)[2]==parsed(reloaded)[2]
        print('PASS native customer billing country chooses BBAN for Norway and IBAN abroad on invoice/credit, independent of language/currency; missing-account controls and original XML preserved; foreign EHF requires explicit receiver identity')
        single=submit(invoice(('MVA 25 % – varelinjer',),posting_date='2026-10-22'))
        english=submit(invoice(('MVA 25 % – varelinjer',),posting_date='2026-10-22',language='en'))
        english_credit=make_return_doc('Sales Invoice',english.name)
        english_credit.posting_date='2026-10-23';english_credit.set_posting_time=1
        english_credit.insert();english_credit.submit()
        assert english_credit.language=='en'
        evidence.append({'name':english_credit.name,'sha256':hashlib.sha256(parsed(english_credit)[2]).hexdigest()})
        weighted=submit(invoice(('MVA 25 % – varelinjer',),posting_date='2026-10-22',items=[{
            'item_code':item.name,'qty':2,'uom':'Kg','conversion_factor':1,'rate':500,'cost_center':company.cost_center,
            'item_tax_template':frappe.db.get_value('Item Tax Template',{'company':C,'title':'MVA 25 % – varelinjer'})}]))
        assert parsed(weighted)[0].xpath('cac:InvoiceLine/cbc:InvoicedQuantity/@unitCode',namespaces=NS)==['KGM']
        mixed=submit(invoice(('MVA 25 % – varelinjer','MVA 15 % – varelinjer','MVA 12 % – varelinjer'),
            posting_date='2026-10-22',apply_discount_on='Net Total',additional_discount_percentage=10))
        assert ehf.money(mixed.net_total)==2700 and ehf.money(mixed.total_taxes_and_charges)==468
        submit(invoice(('Fritatt MVA – nullsats','Unntatt MVA'),posting_date='2026-10-22'))
        rounded=submit(invoice(('MVA 25 % – varelinjer',),posting_date='2026-10-22',disable_rounded_total=0,
            items=[{'item_code':item.name,'qty':1,'rate':333.33,'cost_center':company.cost_center,
                'item_tax_template':frappe.db.get_value('Item Tax Template',{'company':C,'title':'MVA 25 % – varelinjer'})}]))
        assert Decimal(value(parsed(rounded)[0],'cac:LegalMonetaryTotal/cbc:PayableAmount'))==ehf.money(rounded.rounded_total or rounded.grand_total)
        rounded_credit=make_return_doc('Sales Invoice',rounded.name);rounded_credit.posting_date='2026-10-23';rounded_credit.set_posting_time=1
        submit(rounded_credit)
        assert Decimal(value(parsed(rounded_credit)[0],'cac:LegalMonetaryTotal/cbc:PayableAmount'))==abs(ehf.money(rounded_credit.rounded_total or rounded_credit.grand_total))
        if rounded_credit.rounding_adjustment:
            assert Decimal(value(parsed(rounded_credit)[0],'cac:LegalMonetaryTotal/cbc:PayableRoundingAmount'))==abs(ehf.money(rounded_credit.rounding_adjustment))
        eur=submit(invoice(('MVA 25 % – varelinjer',),posting_date='2026-10-22',currency='EUR',conversion_rate=12))
        assert value(parsed(eur)[0],'cac:LegalMonetaryTotal/cbc:PayableAmount')=='1250.00'
        assert not value(parsed(eur)[0],'cac:LegalMonetaryTotal/cbc:PayableRoundingAmount')
        assert value(parsed(eur)[0],'cbc:TaxCurrencyCode')=='NOK'
        assert Decimal(parsed(eur)[0].xpath('cac:TaxTotal/cbc:TaxAmount[@currencyID="NOK"]/text()',namespaces=NS)[0])==3000
        euro_party=submit(invoice(('MVA 25 % – varelinjer',),posting_date='2026-10-22',currency='EUR',conversion_rate=12,
            customer=eur_customer.name,debit_to=eur_account.name))
        assert euro_party.party_account_currency=='EUR' and euro_party.outstanding_amount==1250
        assert value(parsed(euro_party)[0],'cac:LegalMonetaryTotal/cbc:PayableAmount')=='1250.00'
        partial=get_payment_entry('Sales Invoice',eur.name,bank_account=a['1920'],party_amount=7500)
        partial.reference_no='SYNTHETIC-EHF-EUR-PARTIAL';partial.reference_date=partial.posting_date='2026-10-24'
        partial.insert();partial.submit();eur.reload();assert eur.outstanding_amount==7500
        before=ledger();part=ET.fromstring(ehf.xml(eur)[0]);assert ledger()==before
        assert value(part,'cac:LegalMonetaryTotal/cbc:PayableAmount')=='625.00'
        assert value(part,'cac:LegalMonetaryTotal/cbc:PrepaidAmount')=='625.00'
        assert hashlib.sha256(parsed(eur)[2]).hexdigest()==next(r['sha256'] for r in evidence if r['name']==eur.name)
        credit=make_return_doc('Sales Invoice',mixed.name);credit.posting_date='2026-10-23';credit.set_posting_time=1
        credit.insert();credit.submit();root,file,content=parsed(credit)
        assert root.tag.endswith('CreditNote')
        assert value(root,'cac:BillingReference/cac:InvoiceDocumentReference/cbc:ID')==mixed.name
        assert value(root,'cbc:BuyerReference')=='Buyer routing reference'
        evidence.append({'name':credit.name,'sha256':hashlib.sha256(content).hexdigest()})
        payment=get_payment_entry('Sales Invoice',single.name,bank_account=a['1920'])
        payment.reference_no='SYNTHETIC-EHF-PAYMENT';payment.reference_date=payment.posting_date='2026-10-24';payment.insert();payment.submit()
        single.reload();assert single.outstanding_amount==0
        before=ledger();paid=ET.fromstring(ehf.xml(single)[0]);assert ledger()==before
        assert value(paid,'cac:LegalMonetaryTotal/cbc:PrepaidAmount')=='1250.00'
        assert value(paid,'cac:LegalMonetaryTotal/cbc:PayableAmount')=='0.00'
        assert hashlib.sha256(parsed(single)[2]).hexdigest()==next(r['sha256'] for r in evidence if r['name']==single.name)
        # Keep PDF, XML and its real validation result byte-for-byte as ordinary Files.
        all_files=frappe.get_all('File',filters={'attached_to_doctype':'Sales Invoice',
            'attached_to_name':['in',[r['name'] for r in evidence]],'is_private':1},pluck='name')
        fingerprints=[{'name':name,'sha256':hashlib.sha256(Path(frappe.get_doc('File',name).get_full_path()).read_bytes()).hexdigest()} for name in all_files]
        frappe.db.set_default('runtime_ehf_files',frappe.as_json(fingerprints))
        unmapped=deepcopy(single);unmapped.items[0].uom='Unmapped synthetic unit'
        rejected(lambda:ehf.xml(unmapped),'måleenheten')
        no_address=deepcopy(single);no_address.company_address=None
        rejected(lambda:ehf.xml(no_address),'fakturaadresse')
        # XML tooling must fail before any entity expansion or silent rule fallback.
        entity=b'<!DOCTYPE Invoice [<!ENTITY probe SYSTEM "file:///definitely-not-an-invoice">]>'
        content=parsed(single)[2];position=content.index(b'?>')+2
        rejected(lambda:validate(content[:position]+entity+content[position:]),'DOCTYPE')
        # Re-validation must reject altered totals and real identifier errors.
        altered=ET.fromstring(parsed(single)[2]);altered.find('cac:LegalMonetaryTotal/cbc:TaxInclusiveAmount',NS).text='0.00'
        rejected(lambda:validate(ET.tostring(altered)),'EHF-valideringen')
        customer.tax_id='999999984';customer.save()
        bad=invoice(('MVA 25 % – varelinjer',),posting_date='2026-10-22').insert()
        rejected(bad.submit,'EHF-valideringen');bad.reload();assert bad.docstatus==0 and ehf.file_for(bad) is None
        customer.tax_id='999999980';customer.save()
        no_ref=invoice(('MVA 25 % – varelinjer',),posting_date='2026-10-22',po_no='',**{ehf.REFERENCE:' '}).insert()
        rejected(no_ref.submit,'mottakerreferanse')
        # Native fetch_from updates saved drafts; submitted identity and XML stay frozen.
        native_refresh=invoice().insert()
        browser_refresh=invoice(**{ehf.REFERENCE:'Customer tax ID refresh browser'}).insert()
        assert native_refresh.tax_id==browser_refresh.tax_id=='999999980'
        before=ledger();original=parsed(single)[2]
        customer.tax_id='999999999';customer.save()
        assert frappe.db.get_value('Sales Invoice',browser_refresh.name,'tax_id')=='999999980'
        native_refresh.save();native_refresh.reload()
        assert native_refresh.tax_id=='999999999' and native_refresh.docstatus==0
        assert ehf.file_for(native_refresh) is None and ledger()==before
        single.reload()
        assert single.tax_id=='999999980' and parsed(single)[2]==original
        before=ledger();frappe.set_user('Guest')
        try:frappe.get_doc('Sales Invoice',single.name).check_permission('read')
        except frappe.PermissionError:pass
        else:raise AssertionError('Guest read the native EHF invoice')
        frappe.set_user(OWNER);assert ledger()==before
        frappe.db.set_default('runtime_ehf_evidence',frappe.as_json(evidence));frappe.db.commit()
        print('PASS native nonregistered/registered 25/15/12/zero/exempt, mixed discount, EUR/NOK party/base currency and partial payment, rounded credit, pre-registration credit, original XML and embedded Norwegian PDF bytes, single rendering, filename collision, missing original rejection, invalid source/total, ordinary owner and guest denial')
finally:frappe.db.rollback();frappe.destroy()
