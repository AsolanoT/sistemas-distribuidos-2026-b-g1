"""Preserve the historical selection and validate independently frozen current selections."""
import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('verify_lock_tags', ROOT / 'scripts/verify_lock_tags.py')
tags = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tags)

LOCK = json.loads((ROOT / 'tests/fixtures/inf02-historical-dependencies.lock.json').read_text())
ENTRIES = {entry['name']: entry for entry in LOCK['repositories']}

# Owners outside the HU-INF-02 Sales API recovery selection remain untouched.
UNCHANGED = {
    'synkro-auth-db': '6c8270372adca0bee7a6e62a8f14c33a9d8977e5',
    'synkro-products-db': '043e485d16018fc4fb4cd60694c2a521c143ddbd',
    'synkro-customers-db': '4c24733e812adec24658fbce9d8518eda52adda4',
    'synkro-auth-api': 'e3ea374fbfb428e2583b5a776295e60b0e229696',
    'synkro-customers-api': '28caff4f2d4c5e562416db7400061675e4b6766b',
    'synkro-products-api': '8c04934ae5b51417a0b88506cc59734ef7913e64',
    'synkro-workflow': '09a193866f05f3714a0bd1ad6d7559a9f00b3611',
    'synkro-api-gateway': '5e5c3d5bdd67ae8c20eba2eaf2241d43a67adcde',
    'synkro-front': 'c43d024790cfc6345ddd266c04e6967a8d035702',
    'synkro-auth-portal': '15f7334d33822aaace24ec25fa1a1097a43dbad0',
    'synkro-customers-portal': '4208839dad3ccfb8eeb4feff12352c8e4cd73695',
    'synkro-sales-portal': '179dcf5a3bdd2b5fa09d4602cacf61c3a41e761e',
}


class HistoricalInf02CompositionLockTest(unittest.TestCase):
    def test_mongo_selects_the_published_v2_0_1_release(self):
        entry = ENTRIES['synkro-infra-mongo']
        self.assertEqual((entry['selection'], entry['tag']), ('delivered-tag', 'v2.0.1'))
        self.assertEqual(entry['tagObject'], '3683a9ae650b5e6a89a471a34e69343b2ca875cc')
        self.assertEqual(entry['revision'], '8662cbd8a5cd238bcc80e10366491ddf97928fb2')

    def test_sales_db_is_the_exact_release_commit_not_an_equal_tree(self):
        entry = ENTRIES['synkro-sales-db']
        self.assertEqual((entry['selection'], entry['tag']), ('delivered-tag', 'v2.0.0'))
        self.assertEqual(entry['tagObject'], '5bbad891ba71e55ce37607f998c47da6c97e658e')
        self.assertEqual(entry['revision'], '344d917264bbb5ad17c40d2e3a33f217a7a94866')

    def test_no_entry_relies_on_the_delivered_tree_workaround(self):
        self.assertEqual([n for n, e in ENTRIES.items() if e['selection'] == 'delivered-tree'], [])

    def test_products_portal_is_the_reviewed_qa_candidate_without_an_invented_tag(self):
        entry = ENTRIES['synkro-products-portal']
        self.assertEqual(entry['selection'], 'candidate')
        self.assertEqual(entry['revision'], 'ab83beadb61680b3ff2737f435cf49b5066f0076')
        self.assertNotIn('tag', entry)
        self.assertNotIn('tagObject', entry)
        self.assertIn('reviewed QA delivery; main/tag promotion not performed', entry['status'])

    def test_worker_selects_the_reviewed_develop_delivery_without_an_invented_tag(self):
        entry = ENTRIES['synkro-worker']
        self.assertEqual((entry['selection'], entry['revision']), ('candidate', '9e56383d328866f962abddee8fae45322aff5aa8'))
        self.assertNotIn('tag', entry)
        self.assertNotIn('tagObject', entry)
        self.assertIn('reviewed develop delivery', entry['status'])
        self.assertIn('QA/main/tag promotion pending', entry['status'])
        self.assertNotIn('provisional scheduler', entry['status'])

    def test_documentation_revision_is_the_historical_published_main(self):
        self.assertEqual(LOCK['documentationRevision'], '278b084ca1af7ceb7396da203e17b3bc35f32415')

    def test_other_owner_pins_are_unchanged(self):
        for name, revision in UNCHANGED.items():
            self.assertEqual(ENTRIES[name]['revision'], revision, name)

    def test_lock_has_one_entry_per_owner_and_no_moving_reference(self):
        self.assertEqual(len(ENTRIES), len(LOCK['repositories']))
        self.assertEqual(len(ENTRIES), 17)
        for entry in LOCK['repositories']:
            self.assertRegex(entry['revision'], r'^[0-9a-f]{40}$')

    @unittest.skipUnless(all(tags.git(ROOT.parent / n, 'rev-parse', '--verify', '--quiet', 'refs/tags/' + entry['tag'])
                             for n, entry in ((n, ENTRIES[n]) for n in ('synkro-infra-mongo', 'synkro-sales-db'))),
                         'sibling checkouts with the published tags absent (snapshots carry no tags)')
    def test_published_tags_match_the_lock_in_local_siblings(self):
        subset = {'repositories': [ENTRIES['synkro-infra-mongo'], ENTRIES['synkro-sales-db']]}
        self.assertEqual(tags.verify(subset, ROOT.parent), [])


class ActiveCompositionLockTest(unittest.TestCase):
    def test_active_selection_has_exactly_the_known_immutable_owners(self):
        lock = json.loads((ROOT / 'dependencies.lock.json').read_text())
        entries = lock['repositories']
        self.assertEqual({entry['name'] for entry in entries}, set(ENTRIES))
        self.assertEqual(len(entries), 17)
        self.assertRegex(lock['documentationRevision'], r'^[0-9a-f]{40}$')
        for entry in entries:
            with self.subTest(owner=entry['name']):
                self.assertRegex(entry['revision'], r'^[0-9a-f]{40}$')
                self.assertIn(entry['selection'], ('candidate', 'delivered-tag', 'delivered-tree'))
                if entry['selection'] == 'candidate':
                    self.assertNotIn('tag', entry)
                    self.assertNotIn('tagObject', entry)
                else:
                    self.assertRegex(entry['tag'], r'^v[0-9]+\.[0-9]+\.[0-9]+$')
                    self.assertRegex(entry['tagObject'], r'^[0-9a-f]{40}$')


if __name__ == '__main__':
    unittest.main()
