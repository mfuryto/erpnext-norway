"""Verify that the bundled production rules and generator lock retain provenance."""
import hashlib,json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'apps/erpnext_norway/erpnext_norway/ehf_data'

class EHFSources(unittest.TestCase):
    def test_official_rules_and_pinned_generator(self):
        source=json.loads((DATA/'source.json').read_text())
        self.assertEqual(source['mandatory_from'],'2026-08-17')
        self.assertEqual(set(source['files']),{'CEN-EN16931-UBL.sch','PEPPOL-EN16931-UBL.sch','eas.xml'})
        self.assertEqual(source['hotfix_published'],'2026-10-28')
        for name,meta in source['files'].items():
            content=(DATA/name).read_bytes()
            self.assertEqual(hashlib.sha256(content).hexdigest(),meta['sha256'])
            if name.endswith('.sch'):
                self.assertIn('docs.peppol.eu/poacc/billing/3.0/',meta['url'])
                self.assertIn(b'assert',content)
            else:
                from xml.etree import ElementTree as ET
                codes={r.text for r in ET.fromstring(content).findall('.//{*}Code/{*}Id')}
                self.assertEqual(len(codes),83)
                self.assertIn('0007',codes);self.assertIn('0184',codes)
                self.assertNotIn('0037',codes)
        lock=(ROOT/'deploy/ehf-requirements.txt').read_text()
        self.assertIn(source['generator']['revision'],lock)
        self.assertIn(source['generator']['archive_sha256'],lock)
        self.assertIn('074617cb2876e7ecfae29fc0c57904c72e67a77c',lock)
        self.assertIn('628dcc061a7b90c9b21cacb4f63e402e2095c227d7e457acaa319862d1db9f9a',lock)
        self.assertIn('GNU GENERAL PUBLIC LICENSE',(DATA/'LICENSE.edocument_integration.txt').read_text())
        self.assertIn('GNU GENERAL PUBLIC LICENSE',(DATA/'LICENSE.edocument.txt').read_text())
