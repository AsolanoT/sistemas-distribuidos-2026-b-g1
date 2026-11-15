"""HU-INF-06: an optional, validated loopback CORS origin for a human reviewer's own browser.

Pure unit tests only; nothing here starts Docker or the root composition. `full_composition.execute`
itself needs an owned isolated execution (see test_full_composition_guard.py) and is not called here.
"""
import importlib.util
import inspect
from pathlib import Path
import unittest


def module():
    spec = importlib.util.spec_from_file_location('full', Path(__file__).with_name('full_composition.py'))
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


class CorsOriginsTest(unittest.TestCase):
    def setUp(self):
        self.full = module()

    def test_default_is_byte_identical_to_the_long_standing_single_origin(self):
        self.assertEqual(self.full.cors_origins(), 'http://localhost:5173')
        self.assertEqual(self.full.cors_origins(None), 'http://localhost:5173')

    def test_review_uses_one_origin_as_required_by_the_gateway_literal_map(self):
        self.assertEqual(self.full.cors_origins('http://127.0.0.1:17773'),
                         'http://127.0.0.1:17773')

    def test_localhost_with_a_different_port_is_accepted(self):
        self.assertEqual(self.full.cors_origins('http://localhost:18080'),
                         'http://localhost:18080')

    def test_localhost_without_a_port_is_accepted(self):
        self.assertEqual(self.full.cors_origins('http://localhost'), 'http://localhost')

    def test_repeating_the_existing_default_origin_does_not_duplicate_it(self):
        self.assertEqual(self.full.cors_origins('http://localhost:5173'), 'http://localhost:5173')

    def test_a_non_loopback_host_is_refused(self):
        with self.assertRaises(self.full.ops.Failure):
            self.full.cors_origins('http://example.test:5173')

    def test_a_non_http_scheme_is_refused(self):
        with self.assertRaises(self.full.ops.Failure):
            self.full.cors_origins('https://127.0.0.1:17773')

    def test_a_origin_with_a_path_or_trailing_slash_is_refused(self):
        with self.assertRaises(self.full.ops.Failure):
            self.full.cors_origins('http://127.0.0.1:17773/')

    def test_a_credential_or_embedded_userinfo_is_refused(self):
        with self.assertRaises(self.full.ops.Failure):
            self.full.cors_origins('http://user:pass@127.0.0.1:17773')

    def test_an_out_of_range_port_is_refused(self):
        for origin in ('http://127.0.0.1:65536', 'http://localhost:99999', 'http://localhost:0'):
            with self.subTest(origin=origin), self.assertRaises(self.full.ops.Failure):
                self.full.cors_origins(origin)


class SignatureTest(unittest.TestCase):
    def test_execute_gained_only_an_optional_parameter_with_a_none_default(self):
        full = module()
        parameter = inspect.signature(full.execute).parameters['extra_cors_origin']
        self.assertIsNone(parameter.default)

    def test_default_behaviour_keeps_the_fixed_internal_ports(self):
        text = Path(__file__).with_name('full_composition.py').read_text(encoding='utf-8')
        self.assertIn('127.0.0.1:5173', text)
        self.assertIn('127.0.0.1:8000', text)
        self.assertIn("cors_origins(extra_cors_origin)", text)
        self.assertNotIn("'CORS_ALLOWED_ORIGINS': 'http://localhost:5173'", text)


if __name__ == '__main__':
    unittest.main()
