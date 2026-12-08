"""Run in the pinned app image: no database, credentials or external network."""
import json
import unittest
from unittest.mock import patch
import requests
from types import SimpleNamespace
from erpnext_norway import recommand as transport
from erpnext_norway.recommand import Client, TransportError

XML='''<Invoice xmlns="urn:oasis:names:specification:ubl:schema:xsd:Invoice-2" xmlns:cac="urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2" xmlns:cbc="urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2"><cbc:ID>F000123</cbc:ID><cac:AccountingCustomerParty><cac:Party><cbc:EndpointID schemeID="0192">999999980</cbc:EndpointID></cac:Party></cac:AccountingCustomerParty></Invoice>'''


def reply(data, code=200):
    response=requests.Response();response.status_code=code
    response._content=json.dumps(data).encode();return response


class Contract(unittest.TestCase):
    def test_reused_payload_is_unchanged_and_modern_route_is_bounded(self):
        client=Client('synthetic-key','synthetic-secret','stable-request-id')
        with patch.object(client.session,'request',return_value=reply({'success':True,'id':'doc_1','companyId':'company_1'})) as call:
            result=client.send_document('company_1',XML)
        self.assertEqual(result['document_id'],'doc_1')
        args,kw=call.call_args
        self.assertEqual(args,('POST','https://app.recommand.eu/api/v1/company_1/send'))
        self.assertEqual(kw['json'],{'documentType':'xml','document':XML,'recipient':'0192:999999980'})
        self.assertEqual(kw['headers']['Idempotency-Key'],'stable-request-id')
        self.assertEqual(kw['timeout'],(10,60));self.assertFalse(kw['allow_redirects'])
        self.assertTrue(client.session.headers['Authorization'].startswith('Basic '))

    def test_unsafe_replies_never_become_success_or_leak_payload(self):
        for data,code in [({'success':False,'errors':{'xml':XML}},200),
                ({'success':True,'companyId':'company_1'},200),
                ({'success':True,'id':'doc_1','companyId':'other'},200),
                ({'success':True,'id':123,'companyId':'company_1'},200),
                ({'secret':'synthetic-secret','xml':XML},422),({},302)]:
            client=Client('x','y','stable')
            with patch.object(client.session,'request',return_value=reply(data,code)):
                with self.assertRaises(TransportError) as caught:client.send_document('company_1',XML)
            self.assertNotIn('synthetic-secret',str(caught.exception));self.assertNotIn(XML,str(caught.exception))

    def test_cancel_between_validation_and_lock_stops_before_transmission(self):
        # A submitted read snapshot can be stale when another transaction cancels.
        db=SimpleNamespace(get_value=unittest.mock.Mock(return_value=2))
        def refuse(message):raise ValueError(message)
        with patch.object(transport,'invoice',return_value=(SimpleNamespace(name='F000123'),b'original')), \
                patch.object(transport,'settings',return_value=('Playground','company_1','x','y')), \
                patch.object(transport,'frappe',SimpleNamespace(db=db,throw=refuse)), \
                patch.object(requests.Session,'request',side_effect=AssertionError('No outbound request')) as network:
            with self.assertRaisesRegex(ValueError,'kansellert'):
                transport.send.__wrapped__('F000123')
        network.assert_not_called()
        db.get_value.assert_called_once_with('Sales Invoice','F000123','docstatus',for_update=True)

    def test_timeout_and_bad_status_are_explicit(self):
        client=Client('x','y','stable')
        with patch.object(client.session,'request',side_effect=requests.Timeout('secret in exception')):
            with self.assertRaises(TransportError) as caught:client.send_document('company_1',XML)
        self.assertNotIn('secret in exception',str(caught.exception))
        for data in [{'success':False},{'success':True,'document':[]},{}]:
            with patch.object(client.session,'get',return_value=reply(data)):
                with self.assertRaises(TransportError):client.document('doc_1')
        with self.assertRaises(TransportError):client.document('../private')

unittest.main()
