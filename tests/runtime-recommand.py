"""Native request log/password/permissions and upstream client, no external sends."""
import base64,os,json,hashlib,sys
from unittest.mock import patch
import frappe
import requests
from lxml import etree as ET
os.chdir('/home/frappe/frappe-bench/sites')
frappe.init(site='accounting',sites_path='/home/frappe/frappe-bench/sites');frappe.connect()
from erpnext_norway import recommand as r,ehf
frappe.set_user('Administrator')
evidence=json.loads(frappe.db.get_default('runtime_ehf_evidence'))
foreign=json.loads(frappe.db.get_default('runtime_ehf_foreign_evidence') or '[]')
evidence+=foreign
names=[row['name'] for row in evidence]
company=frappe.get_doc('Company','Runtime EHF Example')


def response(data,code=200):
    result=requests.Response();result.status_code=code
    result._content=json.dumps(data).encode();return result


def forbidden(action):
    try: action()
    except (frappe.ValidationError,frappe.PermissionError): pass
    else:raise AssertionError('Expected access/configuration rejection')


if sys.argv[1]=='verify':
    assert company.get_password(r.PREFIX+'secret')=='synthetic-secret'
    for name in names:
        if frappe.db.get_value('Sales Invoice', name, r.MARKER['Playground']):
            with patch.object(requests.Session,'request',side_effect=AssertionError('Duplicate after restore')):
                if frappe.db.exists('Integration Request', r.request_name(frappe.get_doc('Sales Invoice',name),'Playground')):
                    r.send(name)
                else:
                    forbidden(lambda:r.send(name))
    for row in json.loads(frappe.db.get_default('runtime_recommand_evidence')):
        req=frappe.get_doc('Integration Request',row['name'])
        assert req.output==row['output'] and req.data==row['data']
    print('PASS Recommand native requests and encrypted credentials survive exported restore')
else:
    company.set(r.PREFIX+'enabled',0);company.save();frappe.db.commit()
    with patch('requests.Session.request',side_effect=AssertionError('Network prohibited')):
        forbidden(lambda:r.send(names[0]))
    for field,value in [('enabled',1),('mode','Playground'),('company_id','company_test'),('key','synthetic-key'),('secret','synthetic-secret')]:
        company.set(r.PREFIX+field,value)
    company.save();frappe.db.commit()
    assert company.get_password(r.PREFIX+'secret')=='synthetic-secret'
    assert any(p.role=='System Manager' and p.permlevel==1 and p.read and p.write
        for p in frappe.get_meta('Company').permissions)
    assert 'synthetic-secret' not in frappe.db.get_value('Company',company.name,r.PREFIX+'secret')
    sent={};calls=[]
    def request(session,method,url,**kwargs):
        payload=kwargs['json'];content=payload['document'].encode()
        root=ET.fromstring(content);name=root.findtext(ehf.CBC+'ID')
        assert payload['documentType']=='xml' and name in names
        endpoint=root.find('cac:AccountingCustomerParty/cac:Party/cbc:EndpointID',
            {'cac':ehf.CAC[1:-1],'cbc':ehf.CBC[1:-1]})
        assert payload['recipient']==endpoint.get('schemeID')+':'+endpoint.text
        original=ehf.file_for(frappe.get_doc('Sales Invoice',name)).get_content()
        if isinstance(original,str):original=original.encode()
        assert content==original
        # Invoice and credit transport the exact native PDF inside the unchanged
        # source XML; the provider is never asked to generate another PDF.
        binary=root.find('cac:AdditionalDocumentReference/cac:Attachment/cbc:EmbeddedDocumentBinaryObject',
            {'cac':ehf.CAC[1:-1],'cbc':ehf.CBC[1:-1]})
        assert binary is not None and binary.get('mimeCode')=='application/pdf'
        pdf_name=frappe.db.get_value('File',{'attached_to_doctype':'Sales Invoice',
            'attached_to_name':name,'file_name':binary.get('filename'),'is_private':1})
        assert base64.b64decode(binary.text,validate=True)==frappe.get_doc('File',pdf_name).get_content()
        assert 'pdfGeneration' not in payload
        assert url=='https://app.recommand.eu/api/v1/company_test/send'
        assert kwargs['timeout']==(10,60) and kwargs['allow_redirects'] is False
        assert kwargs['headers']['Idempotency-Key']==r.request_name(frappe.get_doc('Sales Invoice',name),'Playground')
        sent['remote_'+name]={'id':'remote_'+name,'companyId':'company_test','success':True,
            'sentOverPeppol':True,'deliveryStatus':'pending','xml':payload['document']}
        calls.append(name)
        return response(sent['remote_'+name])
    frappe.set_user('runtime-ehf@example.invalid')
    other_company=frappe.get_doc('Company',company.name)
    other_company.set(r.PREFIX+'secret','unauthorized-change')
    other_company.save()
    assert frappe.get_doc('Company',company.name).get_password(r.PREFIX+'secret')=='synthetic-secret'
    frappe.db.rollback()
    # A real invoice and credit note use exactly the source number and XML bytes.
    selected=[next(n for n in names
        if bool(frappe.db.get_value('Sales Invoice',n,'is_return'))==credit
        and frappe.db.get_value('Sales Invoice',n,'language')==language)
        for language in ('nb','en') for credit in (False,True)]
    selected+= [row['name'] for row in foreign if row['name'] not in selected]
    for name in selected:
        doc=frappe.get_doc('Sales Invoice',name)
        before=frappe.as_json(frappe.get_all('GL Entry',filters={'voucher_no':name},fields=['name','debit','credit']))
        with patch.object(requests.Session,'request',request):
            result=r.send(name);assert 'Testmiljø' in result['message'] and 'Venter' in result['message']
            assert r.send(name)==result
        assert calls.count(name)==1
        remote=sent['remote_'+name];remote['deliveryStatus']='delivered'
        with patch.object(requests.Session,'get',return_value=response({'success':True,'document':remote})):
            assert 'Testmiljø' in r.status(name)['message']
            assert 'Levert' in r.status(name)['message']
        assert before==frappe.as_json(frappe.get_all('GL Entry',filters={'voucher_no':name},fields=['name','debit','credit']))
        assert frappe.get_doc('Sales Invoice',name).name==name
    # A cancellation after validation must win the native locked status check.
    original_get=frappe.db.get_value
    def cancelled(*args,**kwargs):
        if args[:3]==('Sales Invoice',selected[0],'docstatus') and kwargs.get('for_update'):
            return 2
        return original_get(*args,**kwargs)
    with patch.object(frappe.db,'get_value',side_effect=cancelled), \
            patch.object(requests.Session,'request',side_effect=AssertionError('Cancelled source sent')):
        forbidden(lambda:r.send(selected[0]))
    # Unknown network outcome persists and blocks a blind duplicate send.
    unused=next(n for n in names if n not in selected)
    with patch.object(requests.Session,'request',side_effect=requests.Timeout('synthetic-key MUST NOT LEAK')) as mock:
        assert 'Ingen sikker' in r.send(unused)['message']
        r.send(unused);assert mock.call_count==1
    # HTTP errors/malformed successes cannot become accepted or delivered.
    for body,code in [({'success':False},200),({'success':True},200),({'success':True,'id':'x','companyId':'other'},200),({'secret':'synthetic-secret'},500)]:
        with patch.object(requests.Session,'request',return_value=response(body,code)):
            try:r.Client('x','y','request').send_document('company_test',next(iter(sent.values()))['xml'])
            except r.TransportError as error:assert 'synthetic-secret' not in str(error)
            else:raise AssertionError('Malformed reply accepted')
    # Polling checks company and exact original bytes before accepting delivery.
    remote=sent['remote_'+selected[0]]
    for change in [{'companyId':'other'},{'xml':remote['xml'].replace(selected[0],'OTHER')}]:
        wrong={**remote,**change}
        with patch.object(requests.Session,'get',return_value=response({'success':True,'document':wrong})):
            assert 'stemmer ikke' in r.status(selected[0])['message'] or 'riktig' in r.status(selected[0])['message']
    frappe.set_user('Guest')
    with patch.object(requests.Session,'request',side_effect=AssertionError('Unauthorized network')):
        forbidden(lambda:r.send(selected[0]));forbidden(lambda:r.status(selected[0]))
    frappe.set_user('Administrator')
    # Native cleanup of Integration Request must never re-enable sending.
    reqname=r.request_name(frappe.get_doc('Sales Invoice',unused),'Playground')
    frappe.db.delete('Integration Request',{'name':reqname})
    with patch.object(requests.Session,'request',side_effect=AssertionError('Duplicate after cleanup')):
        forbidden(lambda:r.send(unused))
    rows=frappe.get_all('Integration Request',filters={'integration_request_service':r.SERVICE},fields=['name','output','data'])
    assert rows and 'synthetic-secret' not in frappe.as_json(rows) and 'synthetic-key' not in frappe.as_json(rows)
    frappe.db.set_default('runtime_recommand_evidence',frappe.as_json(rows));frappe.db.commit()
    print('PASS Recommand upstream XML/PDF transport: exact native invoice/credit original bytes, no renumbering/GL changes, duplicate/timeout protection, passwords and negative permissions')
frappe.destroy()
