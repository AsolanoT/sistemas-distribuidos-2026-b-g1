"""Portal-delivery phase markers: a fixed enum is the only owner text the runner reads."""
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('verify_local', ROOT / 'scripts/verify_local.py')
local = importlib.util.module_from_spec(spec)
spec.loader.exec_module(local)
FIXTURE = ROOT / 'tests/fixtures/portal_delivery_phase.py'
GENERIC = 'Suite returned nonzero; private diagnostics suppressed'
SENTINEL = 'sentinel-private-credential'


def load_fixture():
    spec = importlib.util.spec_from_file_location('portal_delivery_phase', FIXTURE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_python(script):
    return subprocess.run([sys.executable, '-c', script], cwd=ROOT, capture_output=True,
                          text=True, timeout=20)


LOAD_FIXTURE_SOURCE = ("import importlib.util\n"
                       f"spec = importlib.util.spec_from_file_location('portal_delivery_phase', {str(FIXTURE)!r})\n"
                       "fixture = importlib.util.module_from_spec(spec)\n"
                       "spec.loader.exec_module(fixture)\n")


class PhaseMarkerHelper(unittest.TestCase):
    def test_tracker_emits_one_fixed_marker_per_phase_and_one_on_failure(self):
        fixture = load_fixture()
        lines = []
        tracker = fixture.phase_tracker(lines.append)
        tracker.enter('network-create')
        tracker.enter('outage')
        tracker.failed()
        self.assertEqual(lines, ['SYNKRO-PORTAL-DELIVERY-PHASE network-create',
                                 'SYNKRO-PORTAL-DELIVERY-PHASE outage',
                                 'SYNKRO-PORTAL-DELIVERY-FAILURE outage'])

    def test_tracker_rejects_an_unknown_phase_without_a_marker(self):
        fixture = load_fixture()
        lines = []
        tracker = fixture.phase_tracker(lines.append)
        with self.assertRaises(ValueError):
            tracker.enter('outage; token=x')
        self.assertEqual(lines, [])

    def test_runner_allowlist_equals_the_fixture_enum(self):
        fixture = load_fixture()
        self.assertEqual(list(fixture.PHASES), list(local.PORTAL_DELIVERY_PHASES))

    def test_suite_enters_the_expected_checkpoints_in_order(self):
        source = (ROOT / 'tests/portal_delivery.py').read_text()
        entered = re.findall(r"tracker\.enter\('([a-z-]+)'\)", source)
        self.assertEqual(entered[:6], ['network-create', 'config', 'build-test', 'up', 'http', 'outage'])
        self.assertLessEqual(set(entered), set(local.PORTAL_DELIVERY_PHASES))
        self.assertIn('tracker.failed()', source)
        self.assertIn("tracker.enter('cleanup')", source)


class SuiteFailure(unittest.TestCase):
    def portal(self):
        with patch.object(sys, 'path', [str(ROOT / 'tests'), *sys.path]):
            spec = importlib.util.spec_from_file_location('portal_under_test', ROOT / 'tests/portal_delivery.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
        return module

    def test_network_failure_does_not_attempt_cleanup_of_an_uncreated_network(self):
        portal = self.portal()
        lines = []
        tracker = load_fixture().phase_tracker(lines.append)
        with patch.object(portal, 'phase_tracker', return_value=tracker), \
                patch.object(portal, 'execution_id', return_value='a' * 32), \
                patch.object(portal.ops, 'run', side_effect=portal.ops.Failure('private')) as command:
            with self.assertRaises(portal.ops.Failure):
                portal.execute()
        self.assertEqual(command.call_count, 1)
        self.assertEqual(command.call_args.args[0][:3], ['docker', 'network', 'create'])
        self.assertEqual(lines[-1], 'SYNKRO-PORTAL-DELIVERY-FAILURE network-create')

    def test_cleanup_does_not_overwrite_the_original_failure_marker(self):
        portal = self.portal()
        lines = []
        tracker = load_fixture().phase_tracker(lines.append)

        def command(args, **kwargs):
            if args[:3] == ['docker', 'network', 'create']:
                return ''
            raise portal.ops.Failure('private')

        with patch.object(portal, 'phase_tracker', return_value=tracker), \
                patch.object(portal, 'execution_id', return_value='a' * 32), \
                patch.object(portal.ops, 'run', side_effect=command):
            with self.assertRaises(portal.ops.Failure):
                portal.execute()
        self.assertIn('SYNKRO-PORTAL-DELIVERY-PHASE cleanup', lines)
        self.assertEqual([line for line in lines if '-FAILURE ' in line],
                         ['SYNKRO-PORTAL-DELIVERY-FAILURE config'])


class RunnerReason(unittest.TestCase):
    def outcome(self, text, code, name='portal-delivery', command=None):
        with tempfile.TemporaryDirectory(prefix='synkro-portal-phase-test-') as folder:
            run = Path(folder)
            (run / '.local-owner').write_text(run.name)
            (run / '.tmp').mkdir()
            env = local.child_environment(run / '.tmp')
            env['SYNKRO_LOCAL_OWNER_FILE'] = str(run / '.execution-ids')
            program = command or [sys.executable, '-c', f'import sys; sys.stderr.write({text!r}); raise SystemExit({code})']
            row = local.run_suites([{'name': name, 'cwd': run, 'command': program, 'requires': []}], {}, env, 20)[0]
            self.assertNotIn(SENTINEL, json.dumps(row))
            return row

    def test_failure_phase_is_kept_as_the_reason_and_exit_is_preserved(self):
        row = self.outcome('SYNKRO-PORTAL-DELIVERY-PHASE network-create\nSYNKRO-PORTAL-DELIVERY-PHASE outage\n'
                           f'{SENTINEL}\nFailed portal-delivery phase: outage\n'
                           'SYNKRO-PORTAL-DELIVERY-FAILURE outage\n', 1)
        self.assertEqual((row['status'], row['exit_code']), ('FAILED', 1))
        self.assertEqual(row['reason'], 'Suite returned nonzero; failed in phase outage; private diagnostics suppressed')
        self.assertEqual(local.aggregate([row], 'available'), 1)

    def test_real_tracker_output_round_trips_through_the_runner(self):
        script = (LOAD_FIXTURE_SOURCE +
                 "tracker = fixture.phase_tracker(lambda line: print(line, file=__import__('sys').stderr))\n"
                 "tracker.enter('network-create'); tracker.enter('standalone'); tracker.failed()\n"
                 "raise SystemExit(1)\n")
        row = self.outcome('', 0, command=[sys.executable, '-c', script])
        self.assertEqual(row['status'], 'FAILED')
        self.assertIn('failed in phase standalone', row['reason'])

    def test_unrecognized_or_forged_text_is_suppressed(self):
        hostile = ('SYNKRO-PORTAL-DELIVERY-FAILURE network-create; docker rm -f everything\n'
                   'prefix SYNKRO-PORTAL-DELIVERY-FAILURE network-create\n'
                   'SYNKRO-PORTAL-DELIVERY-FAILURE NETWORK-CREATE\n'
                   'SYNKRO-PORTAL-DELIVERY-FAILURE unknown-phase\n'
                   'SYNKRO-PORTAL-DELIVERY-FAILURE network-create \n'
                   f'SYNKRO-PORTAL-DELIVERY-FAILURE {SENTINEL}\n')
        row = self.outcome(hostile, 1)
        self.assertEqual((row['status'], row['reason']), ('FAILED', GENERIC))

    def test_missing_diagnostic_uses_the_generic_reason(self):
        self.assertEqual(self.outcome('', 1)['reason'], GENERIC)

    def test_last_entered_phase_is_reported_when_no_failure_marker_exists(self):
        row = self.outcome('SYNKRO-PORTAL-DELIVERY-PHASE network-create\nSYNKRO-PORTAL-DELIVERY-PHASE config\n', 1)
        self.assertEqual(row['reason'], 'Suite returned nonzero; last entered phase config; private diagnostics suppressed')

    def test_markers_never_turn_a_zero_exit_or_another_suite_into_a_phase_report(self):
        marker = 'SYNKRO-PORTAL-DELIVERY-FAILURE network-create\n'
        passed = self.outcome(marker, 0)
        self.assertEqual((passed['status'], passed['reason']), ('PASSED', 'Owning suite completed'))
        self.assertEqual(self.outcome(marker, 1, name='other-suite')['reason'], GENERIC)
        self.assertEqual(self.outcome(marker, 1, name='mongo-sales')['reason'], GENERIC)

    def test_timeout_keeps_failure_status_and_adds_the_last_phase(self):
        with tempfile.TemporaryDirectory(prefix='synkro-portal-phase-test-') as folder:
            run = Path(folder)
            (run / '.local-owner').write_text(run.name)
            (run / '.tmp').mkdir()
            env = local.child_environment(run / '.tmp')
            env['SYNKRO_LOCAL_OWNER_FILE'] = str(run / '.execution-ids')
            code = ("import sys,time; sys.stderr.write('SYNKRO-PORTAL-DELIVERY-PHASE outage\\n'); "
                    "sys.stderr.flush(); time.sleep(30)")
            suite = {'name': 'portal-delivery', 'cwd': run, 'command': [sys.executable, '-c', code],
                     'requires': [], 'timeout': 3}
            row = local.run_suites([suite], {}, env, 20)[0]
        self.assertEqual(row['status'], 'FAILED')
        self.assertIn('timeout', row['reason'])
        self.assertIn('last entered phase outage', row['reason'])


if __name__ == '__main__':
    unittest.main()
