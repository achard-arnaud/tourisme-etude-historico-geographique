import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from audit_reader_lineage import audit

class ReaderLineageTest(unittest.TestCase):
    def test_exact_url_only_and_missing_links_are_not_assertions(self):
        sources = [{'id': 'S1', 'url': 'https://example.org/a/', 'tier': 'T2', 'claims_supported': ['C1']}]
        text = '# Chapter\n[x](https://example.org/a#part)\n[y](https://example.org/other)\n## No links\nText'
        result = audit(text, sources)
        self.assertEqual(result['sections'][0]['registered_sources'][0]['candidate_claims'], ['C1'])
        self.assertEqual(result['sections'][0]['unregistered_urls'], ['https://example.org/other'])
        self.assertEqual(result['sections'][1]['registered_sources'], [])
        self.assertIn('not verified', result['limitations'])

if __name__ == '__main__':
    unittest.main()
