"""Reuse EDocument's recipient fields and ERPNext's native EAS code records."""
import hashlib
import json
from pathlib import Path

import frappe
from lxml import etree as ET

EAS = 'urn:peppol:id:codelist:eas'
SCHEME = 'edocument_electronic_address_scheme'
ADDRESS = 'edocument_electronic_address'
DATA = Path(__file__).with_name('ehf_data')


def schemes():
    content = (DATA / 'eas.xml').read_bytes()
    metadata = json.loads((DATA / 'source.json').read_text())['files']['eas.xml']
    assert hashlib.sha256(content).hexdigest() == metadata['sha256']
    return {row.findtext('{*}Id'): row.findtext('{*}Name') for row in ET.fromstring(content).findall('{*}Code')}


def configure():
    from edocument.install import get_custom_fields
    from frappe.custom.doctype.custom_field.custom_field import create_custom_fields
    from frappe.permissions import add_permission
    fields = []
    for original in get_custom_fields()['Customer']:
        if original['fieldname'] not in (SCHEME, ADDRESS) or frappe.get_meta('Customer').has_field(original['fieldname']):
            continue
        field = dict(original)
        field['insert_after'] = 'custom_norway_ehf_buyer_reference' if field['fieldname'] == SCHEME else SCHEME
        field['depends_on'] = 'eval:doc.custom_norway_invoice_delivery==="EHF"'
        if field['fieldname'] == SCHEME:
            field['link_filters'] = frappe.as_json([['Common Code', 'code_list', '=', EAS]])
        field['description'] = 'Use the receiver’s registered Peppol scheme and identifier. Country or Tax ID alone does not identify a Peppol address.'
        fields.append(field)
    create_custom_fields({'Customer': fields})
    if not frappe.db.exists('Code List', EAS):
        frappe.get_doc({'doctype': 'Code List', 'name': EAS, 'canonical_uri': EAS,
            'title': 'Electronic Address Scheme (EAS)', 'publisher': 'OpenPeppol'}).insert(ignore_permissions=True)
    # Retain existing mappings, labels and defaults; the upstream bulk installer
    # deletes codes/mappings, so only missing official codes are added here.
    for code, title in schemes().items():
        if not frappe.db.exists('Common Code', {'code_list': EAS, 'common_code': code}):
            frappe.get_doc({'doctype': 'Common Code', 'code_list': EAS,
                'common_code': code, 'title': f'{code} - {" ".join(title.split())}'[:140],
                'description': title}).insert(ignore_permissions=True)
    # Initial defaults only; a later administrator revocation must survive migration.
    if fields:
        for doctype in ('Code List', 'Common Code'):
            for role in ('Accounts User', 'Accounts Manager', 'Sales User', 'Sales Manager', 'Sales Master Manager'):
                add_permission(doctype, role, 0, ptype='read')


def validate(customer, country):
    scheme, value = customer.get(SCHEME), customer.get(ADDRESS)
    if country == 'Norway' and not scheme and not value:
        return  # Retain the existing Norwegian 0192 organisation-number route.
    if not scheme or not value or not value.strip():
        frappe.throw('Oppgi mottakerens registrerte elektroniske adresseskjema og Peppol-adresse på kunden.')
    code = frappe.get_doc('Common Code', scheme)
    code.check_permission('read')
    if code.code_list != EAS or code.common_code not in schemes():
        frappe.throw('Velg mottakerens adresseskjema fra Peppols EAS-kodeliste.')
    if value != value.strip() or value.startswith(code.common_code + ':'):
        frappe.throw('Oppgi bare mottaker-ID i elektronisk adresse, uten ytre mellomrom eller adresseskjema foran kolon.')
