"""Reuse Prilk's XML transport client with today's API and native request log.

No invoice generation, renumbering, ledger, subscription or public webhook.
"""
import hashlib
import json
import re

import frappe
import requests
from edocument_integration.recommand_api import RecommandAPIClient
from lxml import etree as ET

from erpnext_norway import ehf

PREFIX = 'custom_norway_recommand_'
SERVICE = 'Recommand EHF'
MARKER = {'Playground': PREFIX+'test_request', 'Production': PREFIX+'live_request'}
BASE = 'https://app.recommand.eu'


def configure():
    from frappe.custom.doctype.custom_field.custom_field import create_custom_fields
    fields = [
        ('section', 'Recommand EHF', 'Tab Break', {}),
        ('enabled', 'Enable Recommand sending', 'Check', {'default': '0'}),
        ('mode', 'Recommand environment', 'Select', {'options': 'Playground\nProduction', 'default': 'Playground'}),
        ('company_id', 'Recommand Company ID', 'Data', {}),
        ('key', 'Recommand API key', 'Password', {}),
        ('secret', 'Recommand API secret', 'Password', {}),
    ]
    last = next(field.fieldname for field in reversed(frappe.get_meta('Company').fields)
        if not field.fieldname.startswith(PREFIX))
    create_custom_fields({'Company': [dict(fieldname=PREFIX+name, label=label,
        fieldtype=kind, insert_after=PREFIX+fields[i-1][0] if i else last,
        permlevel=1, **extra) for i,(name,label,kind,extra) in enumerate(fields)]})
    create_custom_fields({'Sales Invoice': [dict(fieldname=field, label='Recommand '+mode,
        fieldtype='Data', read_only=1, no_copy=1, print_hide=1, insert_after=ehf.XML)
        for mode,field in MARKER.items()]})
    # Ordinary native field-level access: only System Manager configures keys.
    if not any(p.role == 'System Manager' and p.permlevel == 1
            for p in frappe.get_meta('Company').permissions):
        from frappe.permissions import add_permission, update_permission_property
        add_permission('Company', 'System Manager', 1)
        update_permission_property('Company', 'System Manager', 1, 'write', 1)


class TransportError(Exception):
    """Safe error without credentials, personal data or XML payload."""


class Client(RecommandAPIClient):
    """Keep upstream authentication, XML payload construction and result shape.

    Its old URL, unbounded requests and payload error logging cannot be used.
    All HTTP goes through this override, including failures before upstream logs.
    """
    def __init__(self, key, secret, request_id=None):
        super().__init__(key, secret, BASE)
        self.request_id = request_id

    def _make_request(self, method, endpoint, **kwargs):
        match = re.fullmatch(r'/api/peppol/([A-Za-z0-9_-]+)/sendDocument', endpoint)
        if method != 'POST' or not match:
            raise TransportError('Uventet Recommand-kall er blokkert.')
        try:
            response = self.session.request('POST', BASE+'/api/v1/'+match[1]+'/send',
                headers={'Idempotency-Key': self.request_id}, timeout=(10, 60),
                allow_redirects=False, **kwargs)
        except requests.RequestException:
            raise TransportError('Ingen sikker sendekvittering. Kontroller utfallet hos Recommand før nytt forsøk.') from None
        if not response.ok or response.is_redirect:
            raise TransportError(f'Recommand svarte HTTP {response.status_code}. Kontroller utfallet før nytt forsøk.')
        try:
            result = response.json()
        except ValueError:
            raise TransportError('Uleselig sendekvittering. Kontroller utfallet hos Recommand.') from None
        if (not isinstance(result, dict) or result.get('success') is not True
                or not isinstance(result.get('id'), str)
                or not re.fullmatch(r'[A-Za-z0-9_-]+', result['id'])
                or result.get('companyId') != match[1]):
            raise TransportError('Sendekvitteringen mangler bekreftet dokument-ID eller riktig foretak. Kontroller Recommand.')
        return response

    def document(self, document_id):
        if not re.fullmatch(r'[A-Za-z0-9_-]+', document_id):
            raise TransportError('Ugyldig Recommand dokument-ID.')
        try:
            response = self.session.get(BASE+'/api/v1/documents/'+document_id,
                timeout=(10, 60), allow_redirects=False)
            if response.status_code != 200:
                raise TransportError(f'Statusoppslag svarte HTTP {response.status_code}.')
            result = response.json()
        except (requests.RequestException, ValueError):
            raise TransportError('Status kunne ikke hentes. Fakturaen er ikke sendt på nytt.') from None
        if not isinstance(result, dict) or result.get('success') is not True:
            raise TransportError('Statusoppslaget mangler gyldig svar.')
        document = result.get('document')
        if not isinstance(document, dict):
            raise TransportError('Statusoppslaget mangler et dokument.')
        return document


def settings(doc):
    company = frappe.get_doc('Company', doc.company)
    company.check_permission('read')
    if not company.get(PREFIX+'enabled'):
        frappe.throw('Aktiver og konfigurer Recommand på foretaket først.')
    mode, company_id = company.get(PREFIX+'mode'), company.get(PREFIX+'company_id')
    if mode not in ('Playground', 'Production') or not re.fullmatch(r'[A-Za-z0-9_-]+', company_id or ''):
        frappe.throw('Velg Recommand-miljø og gyldig Company ID på foretaket.')
    key, secret = (company.get_password(PREFIX+field, raise_exception=False) for field in ('key','secret'))
    if not key or not secret:
        frappe.throw('Lagre Recommand-nøkkel og hemmelighet på foretaket, aldri i chat eller Git.')
    return mode, company_id, key, secret


def invoice(name, status_only=False):
    doc = frappe.get_doc('Sales Invoice', name)
    doc.check_permission('write')
    if doc.docstatus not in ((1, 2) if status_only else (1,)) or doc.get(ehf.CHANNEL) != 'EHF':
        frappe.throw('Velg en bokført EHF-faktura eller kreditnota.')
    file = ehf.file_for(doc)
    if not file:
        frappe.throw('Det opprinnelige EHF-vedlegget mangler.')
    file.check_permission('read')
    content = file.get_content()
    if isinstance(content, str):
        content = content.encode('utf-8')
    from erpnext_norway.ehf_validation import validate
    validate(content)
    root = ET.fromstring(content, ET.XMLParser(resolve_entities=False, no_network=True))
    if root.findtext(ehf.CBC+'ID') != doc.name:
        frappe.throw('Fakturanummeret i EHF-filen stemmer ikke med ERPNext.')
    return doc, content


def request_name(doc, mode):
    # Stable across credentials/company-ID changes: changing settings cannot resend.
    return 'recommand-'+hashlib.sha256((doc.name+'\n'+mode).encode()).hexdigest()[:40]


def summary(request):
    output = json.loads(request.output or '{}')
    data = json.loads(request.data)
    state = output.get('deliveryStatus')
    labels = {'delivered': 'Levert til mottakers aksesspunkt', 'failed': 'Levering mislyktes',
        'pending': 'Venter på levering', 'sending': 'Sending pågår'}
    text = labels.get(state, 'Levering er ikke bekreftet')
    if request.error:
        text = request.error
    if data['mode'] == 'Playground':
        text = 'Testmiljø – '+text+' (ingen bekreftet produksjonslevering)'
    return {'message': text, 'document_id': output.get('id'), 'request': request.name}


def record(request, result):
    # Store only the real transport fields, never request headers/keys or full XML.
    fields = ('id','companyId','deliveryStatus','sentOverPeppol','peppolMessageId','envelopeId')
    safe = {field: result.get(field) for field in fields}
    if safe['deliveryStatus'] == 'delivered' and safe['sentOverPeppol'] is not True:
        safe['deliveryStatus'] = 'unknown'
    status = 'Completed' if safe['deliveryStatus'] == 'delivered' else 'Authorized'
    if result.get('deliveryStatus') == 'failed':
        status = 'Failed'
    encoded = frappe.as_json({'request': request.name, 'source': request.reference_docname,
        'request_data': json.loads(request.data), 'response': safe})
    filename = request.reference_docname+'-recommand-'+hashlib.sha256(encoded.encode()).hexdigest()[:16]+'.json'
    from frappe.utils.file_manager import get_content_hash, save_file
    if not frappe.db.exists('File', {'attached_to_doctype': 'Sales Invoice',
            'attached_to_name': request.reference_docname, 'content_hash': get_content_hash(encoded.encode()), 'is_private': 1}):
        save_file(filename, encoded, 'Sales Invoice', request.reference_docname, is_private=1)
    request.db_set({'output': frappe.as_json(safe), 'status': status, 'error': None})
    return summary(request.reload())


@frappe.whitelist(methods=['POST'])
def send(name):
    doc, content = invoice(name)
    mode, company_id, key, secret = settings(doc)
    reqname = request_name(doc, mode)
    # Native row lock serializes double clicks across processes. Persist the
    # request BEFORE network I/O, so a crash never silently permits a second send.
    if frappe.db.get_value('Sales Invoice', doc.name, 'docstatus', for_update=True) != 1:
        frappe.throw('Fakturaen ble kansellert før sendeforsøket. Last inn dokumentet på nytt.')
    marker = frappe.db.get_value('Sales Invoice', doc.name, MARKER[mode])
    if marker and not frappe.db.exists('Integration Request', reqname):
        frappe.throw('Sending er allerede forsøkt. Integrasjonsloggen er ryddet; bruk kvitteringsvedlegget og Recommand til kontroll. Ikke send på nytt.')
    if frappe.db.exists('Integration Request', reqname):
        existing = frappe.get_doc('Integration Request', reqname)
        data = json.loads(existing.data)
        if data['company_id'] != company_id or data['xml_sha256'] != hashlib.sha256(content).hexdigest():
            frappe.throw('Oppsett eller EHF-fil er endret etter sendeforsøket. Kontroller original sending.')
        return summary(existing)
    request = frappe.get_doc({'doctype': 'Integration Request', 'integration_request_service': SERVICE,
        'status': 'Queued', 'request_id': reqname, 'reference_doctype': doc.doctype,
        'reference_docname': doc.name, 'data': frappe.as_json({'xml_sha256': hashlib.sha256(content).hexdigest(),
            'mode': mode, 'company_id': company_id}), 'url': BASE+'/api/v1/'+company_id+'/send'})
    request.insert(ignore_permissions=True, set_name=reqname)
    doc.db_set(MARKER[mode], reqname, update_modified=False)
    frappe.db.commit()
    try:
        result = Client(key, secret, reqname).send_document(company_id, content)['response']
        return record(request, result)
    except TransportError as error:
        request.db_set({'status': 'Failed', 'error': str(error)})
        return summary(request.reload())


@frappe.whitelist(methods=['POST'])
def status(name):
    doc, content = invoice(name, status_only=True)
    mode, company_id, key, secret = settings(doc)
    reqname = request_name(doc, mode)
    if not frappe.db.exists('Integration Request', reqname):
        if doc.get(MARKER[mode]):
            return {'message': 'Tidligere sending finnes. Se kvitteringsvedlegget og leveringsstatus hos Recommand.'}
        return {'message': 'EHF-filen er klargjort. Ingen sending er registrert.'}
    request = frappe.get_doc('Integration Request', reqname)
    data = json.loads(request.data)
    output = json.loads(request.output or '{}')
    if data['company_id'] != company_id or data['xml_sha256'] != hashlib.sha256(content).hexdigest():
        frappe.throw('Oppsett eller EHF-fil er endret etter sendeforsøket. Kontroller original sending.')
    if not output.get('id'):
        return summary(request)
    try:
        result = Client(key, secret).document(output['id'])
        if result.get('id') != output['id'] or result.get('companyId') != company_id:
            raise TransportError('Status gjelder ikke riktig dokument og foretak.')
        # Provider's stored XML is the evidence for original identity and bytes.
        stored = result.get('xml', '').encode('utf-8')
        if hashlib.sha256(stored).hexdigest() != data['xml_sha256']:
            raise TransportError('Recommands lagrede XML stemmer ikke med ERPNext-originalen. Undersøk før levering godtas.')
        return record(request, result)
    except TransportError as error:
        return {'message': str(error), 'document_id': output['id']}
