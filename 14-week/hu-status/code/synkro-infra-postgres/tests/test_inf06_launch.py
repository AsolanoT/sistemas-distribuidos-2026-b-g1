"""Explicit supplements cannot change full acceptance or expose a Docker daemon."""
from pathlib import Path
import importlib.util
import sys
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))


def launch():
    spec = importlib.util.spec_from_file_location('inf06_launch', ROOT / 'scripts/inf06_launch.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class SupplementLaunchTest(unittest.TestCase):
    def test_no_supplement_has_no_public_ports(self):
        self.assertEqual(launch().published_ports(None), [])

    def test_sales_check_has_no_public_ports(self):
        self.assertEqual(launch().published_ports('sales-persistence'), [])

    def test_review_mappings_are_loopback_only_and_never_publish_daemon(self):
        for choice, front, gateway in [('review-main', 17773, 18080), ('review-develop', 17774, 18081)]:
            with self.subTest(choice=choice):
                self.assertEqual(launch().published_ports(choice),
                                 ['-p', f'127.0.0.1:{front}:5173', '-p', f'127.0.0.1:{gateway}:8000'])

    def test_unknown_supplement_is_refused(self):
        for name in ['x', 'review-main;rm', '../review-main', '', 'review-main:2375']:
            with self.subTest(name=name), self.assertRaises(ValueError):
                launch().published_ports(name)

    def test_supplement_cannot_use_full_scope_or_mix_with_selected_suites(self):
        module = launch()
        for scope, suites in [('full', None), ('available', ['full-platform-acceptance'])]:
            with self.subTest(scope=scope), self.assertRaises(ValueError):
                module.validate('sales-persistence', scope, suites)
        module.validate(None, 'full', None)
        module.validate('sales-persistence', 'available', None)

    def test_sales_plan_uses_real_script_and_all_owner_requirements(self):
        module = launch()
        plan = module.plan('sales-persistence', ROOT.parent, ['owner-a', 'owner-b'])
        self.assertEqual(plan['name'], 'inf06-sales-persistence')
        self.assertEqual(plan['command'][-1], str(ROOT / 'tests/inf06_sales_persistence.py'))
        self.assertEqual(plan['requires'], ['docker', 'python-test-dependencies', 'owner-a', 'owner-b'])
        self.assertEqual(plan['timeout'], 9000)

    def test_review_plan_passes_only_its_fixed_external_origin(self):
        plan = launch().plan('review-main', ROOT.parent, [])
        self.assertEqual(plan['name'], 'inf06-review')
        self.assertEqual(plan['command'][-4:], ['--origin', 'http://127.0.0.1:17773', '--max-wait-seconds', '21600'])
        self.assertEqual(plan['timeout'], 22500)


class VerifierWiringTest(unittest.TestCase):
    def verifier(self):
        spec = importlib.util.spec_from_file_location('inf06_local_under_test', ROOT / 'scripts/verify_local.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def test_default_full_plan_still_contains_twenty_one_suites(self):
        module = self.verifier()
        names = [row['name'] for row in module.suites(ROOT.parent, 'bash', 'node', 'a' * 32)]
        self.assertEqual(len(names), 21)
        self.assertFalse(any(name.startswith('inf06-') for name in names))

    def test_incompatible_flags_fail_before_creating_an_execution(self):
        module = self.verifier()
        for extra in [['--scope', 'full'], ['--scope', 'available', '--suite', 'full-platform-acceptance']]:
            with self.subTest(extra=extra), mock.patch.object(module, 'create_run') as create:
                with self.assertRaises(SystemExit) as caught:
                    module.main(['--source-workspace', str(ROOT.parent), '--supplement', 'sales-persistence', *extra])
                self.assertEqual(caught.exception.code, 2)
                create.assert_not_called()


if __name__ == '__main__':
    unittest.main()
