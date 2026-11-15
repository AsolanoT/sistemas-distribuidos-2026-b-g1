"""Protocol of the HU-INF-06 local persistent review entry point.

No Docker and no network; a fake login client and a fake clock stand in for the real ones. Nothing here
starts the root composition (see test_full_composition_guard.py for the owner guard itself).
"""
import json
import os
from pathlib import Path
import sys
import tempfile
import types
import unittest
import io
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tests'))
sys.path.insert(0, str(ROOT / 'scripts'))
import inf06_review as review  # noqa: E402
import operations as ops  # noqa: E402

PASSWORD = 'fixture-admin-password-9q2'


class FakeApi:
    def __init__(self, accept=True):
        self.accept, self.calls = accept, []

    def call(self, method, path, token=None, body=None, key=None):
        self.calls.append((method, path))
        if path == '/api/v1/auth/login':
            if self.accept and body.get('password') == PASSWORD:
                return 200, {'accessToken': 'token-does-not-matter'}
            return 401, None
        raise AssertionError('unexpected request ' + method + ' ' + path)


class FakeClock:
    """Deterministic time: `sleep` advances `now` and may run a scripted side effect."""
    def __init__(self):
        self.now, self.script, self.sleeps = 0.0, {}, 0

    def clock(self):
        return self.now

    def sleep(self, seconds):
        self.sleeps += 1
        self.now += seconds
        action = self.script.pop(round(self.now), None)
        if action:
            action()


def context(folder):
    return types.SimpleNamespace(admin_email='root-admin@example.test', admin_password=PASSWORD,
                                 origin='http://localhost:5173', project='synkro-infra-test-abc-source', folder=folder)


class ReviewCallbackTest(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory(prefix='inf06-review-test-')
        self.addCleanup(self.directory.cleanup)
        self.folder = Path(self.directory.name)

    def test_private_access_and_public_ready_files_are_written_and_the_private_one_is_owner_only(self):
        clock = FakeClock()
        clock.script[2] = lambda: (self.folder / review.STOP_FILE).write_text('stop')
        announced = []
        result = review.build_callback(100, api=FakeApi(), clock=clock.clock, sleep=clock.sleep,
                                       announce=announced.append)(context(self.folder))
        self.assertEqual(result, {'inf06_review': {'ready': True, 'login_verified': True, 'stopped_by': 'stop-file'}})
        self.assertEqual(len(announced), 1)
        self.assertEqual(announced[0]['folder'], str(self.folder))
        self.assertEqual(announced[0]['stop_file'], str(self.folder / review.STOP_FILE))
        self.assertNotIn(PASSWORD, json.dumps(announced[0]))
        self.assertNotIn('root-admin@example.test', json.dumps(announced[0]))
        private = json.loads((self.folder / review.PRIVATE_ACCESS).read_text(encoding='utf-8'))
        self.assertEqual(private, {'email': 'root-admin@example.test', 'password': PASSWORD, 'origin': 'http://localhost:5173'})
        if os.name != 'nt':
            self.assertEqual((self.folder / review.PRIVATE_ACCESS).stat().st_mode & 0o777, 0o600)
        public = (self.folder / review.PUBLIC_READY).read_text(encoding='utf-8')
        self.assertNotIn(PASSWORD, public)
        self.assertNotIn('root-admin@example.test', public)
        self.assertTrue(json.loads(public)['ready'])

    def test_a_timeout_without_a_stop_file_is_reported_honestly_and_never_hangs(self):
        clock = FakeClock()
        result = review.build_callback(5, api=FakeApi(), clock=clock.clock, sleep=clock.sleep,
                                       announce=lambda paths: None)(context(self.folder))
        self.assertEqual(result['inf06_review']['stopped_by'], 'timeout')
        self.assertLess(clock.sleeps, 10)

    def test_login_failure_is_a_fixture_failure_with_a_safe_category_only(self):
        with self.assertRaises(ops.Failure) as caught:
            review.build_callback(5, api=FakeApi(accept=False), clock=FakeClock().clock, sleep=lambda s: None,
                                  announce=lambda paths: None)(context(self.folder))
        self.assertIn('review-login-failed', str(caught.exception))
        self.assertNotIn(PASSWORD, str(caught.exception))

    def test_a_login_failure_writes_no_private_or_public_file(self):
        with self.assertRaises(ops.Failure):
            review.build_callback(5, api=FakeApi(accept=False), clock=FakeClock().clock, sleep=lambda s: None)(context(self.folder))
        self.assertFalse((self.folder / review.PRIVATE_ACCESS).exists())
        self.assertFalse((self.folder / review.PUBLIC_READY).exists())

    def test_default_callback_is_directly_usable_as_after_healthy(self):
        self.assertTrue(callable(review.callback))

    def test_an_external_origin_overrides_the_internal_one_for_the_human_facing_files(self):
        clock = FakeClock()
        clock.script[2] = lambda: (self.folder / review.STOP_FILE).write_text('stop')
        announced = []
        review.build_callback(100, origin='http://127.0.0.1:17773', api=FakeApi(), clock=clock.clock,
                             sleep=clock.sleep, announce=announced.append)(context(self.folder))
        self.assertEqual(announced[0]['origin'], 'http://127.0.0.1:17773')
        private = json.loads((self.folder / review.PRIVATE_ACCESS).read_text(encoding='utf-8'))
        self.assertEqual(private['origin'], 'http://127.0.0.1:17773')
        public = json.loads((self.folder / review.PUBLIC_READY).read_text(encoding='utf-8'))
        self.assertEqual(public['origin'], 'http://127.0.0.1:17773')

    def test_without_an_external_origin_the_internal_one_is_shown_instead(self):
        clock = FakeClock()
        clock.script[2] = lambda: (self.folder / review.STOP_FILE).write_text('stop')
        announced = []
        review.build_callback(100, api=FakeApi(), clock=clock.clock, sleep=clock.sleep,
                             announce=announced.append)(context(self.folder))
        self.assertEqual(announced[0]['origin'], 'http://localhost:5173')


class WiringTest(unittest.TestCase):
    def source(self, path):
        return (ROOT / path).read_text(encoding='utf-8')

    def test_entry_reuses_the_existing_full_root_fixture_and_owner_guard(self):
        text = self.source('tests/inf06_review.py')
        self.assertIn('full_composition.execute(after_healthy=', text)
        self.assertIn('owner_guard(', text)
        self.assertNotIn('docker compose', text)

    def test_cli_accepts_the_launchers_origin_flag_and_threads_it_into_cors(self):
        text = self.source('tests/inf06_review.py')
        self.assertIn("'--origin'", text)
        self.assertIn('extra_cors_origin=origin', text)

    def test_module_is_independent_of_the_canonical_full_composition_entrypoint(self):
        self.assertNotIn('inf06_review', self.source('tests/full_composition.py'))
        self.assertNotIn('inf06_review', self.source('scripts/operations.py'))

    def test_no_generic_keep_all_or_skip_cleanup_flag_exists(self):
        for flag in ('--keep-all', '--skip-cleanup', '--keep'):
            with self.subTest(flag=flag), mock.patch.object(review, 'execute') as execute:
                with mock.patch('sys.stderr', new=io.StringIO()), self.assertRaises(SystemExit) as caught:
                    review.main([flag])
                self.assertEqual(caught.exception.code, 2)
                execute.assert_not_called()

    def test_module_never_resets_or_fetches_an_existing_administrator(self):
        text = self.source('tests/inf06_review.py')
        for banned in ('ALTER ROLE', 'UPDATE system_user', 'reset_password', 'docker exec', 'env.sql', '.sql(',
                       'SELECT * FROM system_user', 'InitialAdminCli'):
            self.assertNotIn(banned, text)

    def test_stop_signal_is_scoped_to_this_runs_own_folder_not_a_global_switch(self):
        text = self.source('tests/inf06_review.py')
        self.assertIn('context.folder / STOP_FILE', text)

    def test_private_file_is_never_treated_as_evidence(self):
        text = self.source('tests/inf06_review.py')
        self.assertNotIn('write_evidence', text)
        self.assertNotIn('sanitize(', text)

    def test_the_handoff_announcement_has_a_fixed_grep_prefix_and_no_credential_fields(self):
        text = self.source('tests/inf06_review.py')
        self.assertIn('INF06-REVIEW-READY', text)
        self.assertNotIn("'password'", text.split('def handoff_paths')[1].split('def build_callback')[0])


if __name__ == '__main__':
    unittest.main()
