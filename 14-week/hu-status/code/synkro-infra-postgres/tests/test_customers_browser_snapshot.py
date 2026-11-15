"""The owner's browser acceptance rewrites tracked evidence and may leave a new capture; later suites need
the snapshot exactly clean, and a failing run must still be reported as itself (HU-INF-02)."""
import importlib.util
import json
import os
import subprocess
import tempfile
import unittest
import unittest.mock
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('customers_browser', ROOT / 'tests/customers_browser.py')
browser = importlib.util.module_from_spec(spec)
spec.loader.exec_module(browser)

SENTINEL = 'Disposable-' + 'ab12cd34' * 6 + '!'


def make_portal(folder, ignore_raw=True, extra=None):
    """Disposable Git fixture shaped like the pinned Customers Portal snapshot (tracked result + screenshot)."""
    portal = Path(folder) / 'synkro-customers-portal'
    (portal / 'evidence/raw').mkdir(parents=True)
    git = lambda *args: subprocess.run(['git', '-C', str(portal), *args], check=True, capture_output=True, text=True).stdout
    git('init')
    git('config', 'user.email', 'fixture@synkro.test'); git('config', 'user.name', 'Fixture')
    git('config', 'core.autocrlf', 'false')
    (portal / '.gitignore').write_text('evidence/raw/\n.acceptance/\n' + (extra or ''))
    (portal / 'evidence/browser-result.json').write_text('{"status": "recorded by owner"}\n')
    (portal / 'evidence/customers-mobile.png').write_bytes(b'recorded screenshot')
    git('add', '.'); git('commit', '-m', 'owner evidence')
    return portal, git, git('rev-parse', 'HEAD').strip()


class CustomersHostLogoutTest(unittest.TestCase):
    logout = "await page.getByRole('button',{name:'Cerrar sesión'}).click();"

    def test_sidebar_follows_real_account_menu_at_all_three_role_transitions(self):
        source = (self.logout + "await expect(page).toHaveURL(/\\/login/);\n") * 3
        updated = browser.host_logout(source, sidebar=True)
        self.assertEqual(updated.count("name: /^Menú de cuenta de /"), 3)
        self.assertEqual(updated.count("getByRole('menuitem', { name: 'Cerrar sesión', exact: true })"), 3)
        self.assertEqual(updated.count('await expect(page).toHaveURL'), 3)
        self.assertNotIn(self.logout, updated)
        self.assertNotIn('request.post', updated)

    def test_legacy_host_keeps_owners_original_browser_flow(self):
        source = self.logout * 3
        self.assertEqual(browser.host_logout(source, sidebar=False), source)

    def test_sidebar_refuses_missing_or_extra_role_transition(self):
        for count in (0, 1, 2, 4):
            with self.subTest(count=count), self.assertRaises(RuntimeError):
                browser.host_logout(self.logout * count, sidebar=True)

    def test_repeated_adaptation_is_rejected(self):
        updated = browser.host_logout(self.logout * 3, sidebar=True)
        with self.assertRaises(RuntimeError):
            browser.host_logout(updated, sidebar=True)


class CustomersBrowserSnapshotTest(unittest.TestCase):
    def test_owner_result_is_read_then_the_tracked_file_is_restored(self):
        with tempfile.TemporaryDirectory() as folder:
            portal, git, _ = make_portal(folder)
            baseline = browser.owner_evidence_baseline(portal)
            (portal / 'evidence/browser-result.json').write_text(json.dumps({'status': 'PASS'}))
            self.assertEqual(browser.read_owner_result(portal, baseline), {'status': 'PASS'})
            self.assertEqual(git('status', '--porcelain'), '')

    def test_screenshots_the_owner_tracks_are_restored_with_its_result(self):
        with tempfile.TemporaryDirectory() as folder:
            portal, git, _ = make_portal(folder)
            baseline = browser.owner_evidence_baseline(portal)
            (portal / 'evidence/browser-result.json').write_text(json.dumps({'status': 'PASS'}))
            (portal / 'evidence/customers-mobile.png').write_bytes(b'new screenshot')
            self.assertEqual(browser.read_owner_result(portal, baseline), {'status': 'PASS'})
            self.assertEqual(git('status', '--porcelain'), '')

    def test_private_acceptance_directory_is_removed_so_the_next_suite_sees_a_clean_snapshot(self):
        with tempfile.TemporaryDirectory() as folder:
            portal = Path(folder) / 'synkro-customers-portal'
            portal.mkdir()
            git = lambda *args: subprocess.run(['git', '-C', str(portal), *args], check=True, capture_output=True, text=True).stdout
            git('init')
            git('config', 'user.email', 'fixture@synkro.test'); git('config', 'user.name', 'Fixture')
            (portal / 'README.md').write_text('owner\n')
            git('add', '.'); git('commit', '-m', 'owner')
            private = browser.private_directory(portal)
            (private / 'infra-acceptance.mjs').write_text('generated\n')
            self.assertNotEqual(git('status', '--porcelain'), '')
            browser.discard_private_directory(portal)
            self.assertFalse(private.exists())
            self.assertEqual(git('status', '--porcelain'), '')
            browser.discard_private_directory(portal)  # already gone: nothing to do

    def test_owner_files_inside_an_existing_private_directory_are_never_removed(self):
        with tempfile.TemporaryDirectory() as folder:
            portal = Path(folder)
            (portal / '.acceptance').mkdir()
            (portal / '.acceptance/owner.txt').write_text('kept\n')
            browser.discard_private_directory(portal)
            self.assertTrue((portal / '.acceptance/owner.txt').exists())

    def test_owner_harness_waits_for_the_real_server_and_database(self):
        # Same race as the Workflow joint harness: socket pg_isready answers the init server.
        source = "await wait(()=>docker(['exec',pg,'pg_isready','-U','postgres'],{allowFailure:true}).status===0);"
        fixed = browser.ready_database(source)
        self.assertIn("'pg_isready','-h','127.0.0.1','-U','postgres','-d','synkro'", fixed)
        with self.assertRaises(RuntimeError):
            browser.ready_database(fixed)


class NewCaptureRetirementTest(unittest.TestCase):
    def test_a_new_untracked_failure_capture_is_retired_and_the_next_verify_snapshot_is_clean(self):
        # The owner writes evidence/failure.png only on FAIL; it is never committed and .gitignore only
        # excludes evidence/raw/, so `git checkout -- evidence` alone leaves the snapshot dirty.
        with tempfile.TemporaryDirectory() as folder:
            portal, git, revision = make_portal(folder)
            baseline = browser.owner_evidence_baseline(portal)
            (portal / 'evidence/browser-result.json').write_text(json.dumps({'status': 'FAIL'}))
            (portal / 'evidence/failure.png').write_bytes(b'new failure capture, never committed')
            self.assertEqual(browser.read_owner_result(portal, baseline), {'status': 'FAIL'})
            self.assertFalse((portal / 'evidence/failure.png').exists())
            self.assertEqual(git('status', '--porcelain'), '')
            browser.local.verify_snapshot(portal, revision)  # what the next suite does first

    def test_ignored_raw_diagnostics_and_tracked_files_are_preserved(self):
        with tempfile.TemporaryDirectory() as folder:
            portal, git, revision = make_portal(folder)
            baseline = browser.owner_evidence_baseline(portal)
            (portal / 'evidence/raw/diagnostic.log').write_text('owner-only raw diagnostic, never published')
            (portal / 'evidence/browser-result.json').write_text(json.dumps({'status': 'FAIL'}))
            (portal / 'evidence/failure.png').write_bytes(b'new')
            browser.read_owner_result(portal, baseline)
            self.assertEqual((portal / 'evidence/raw/diagnostic.log').read_text(), 'owner-only raw diagnostic, never published')
            self.assertEqual((portal / 'evidence/customers-mobile.png').read_bytes(), b'recorded screenshot')
            browser.local.verify_snapshot(portal, revision)

    def test_an_ignored_failure_capture_is_not_touched(self):
        with tempfile.TemporaryDirectory() as folder:
            portal, git, revision = make_portal(folder, extra='evidence/failure.png\n')
            baseline = browser.owner_evidence_baseline(portal)
            (portal / 'evidence/failure.png').write_bytes(b'ignored by the owner repository')
            browser.read_owner_result(portal, baseline)
            self.assertEqual((portal / 'evidence/failure.png').read_bytes(), b'ignored by the owner repository')

    def test_a_tracked_failure_capture_is_restored_not_removed(self):
        with tempfile.TemporaryDirectory() as folder:
            portal, git, revision = make_portal(folder)
            (portal / 'evidence/failure.png').write_bytes(b'committed by the owner')
            git('add', '.'); git('commit', '-m', 'tracked capture')
            revision = git('rev-parse', 'HEAD').strip()
            baseline = browser.owner_evidence_baseline(portal)
            (portal / 'evidence/failure.png').write_bytes(b'rewritten by this attempt')
            browser.read_owner_result(portal, baseline)
            self.assertEqual((portal / 'evidence/failure.png').read_bytes(), b'committed by the owner')
            browser.local.verify_snapshot(portal, revision)

    def test_a_capture_that_existed_before_the_attempt_is_preserved(self):
        with tempfile.TemporaryDirectory() as folder:
            portal, git, _ = make_portal(folder)
            (portal / 'evidence/failure.png').write_bytes(b'somebody else, before this run')
            baseline = browser.owner_evidence_baseline(portal)
            browser.read_owner_result(portal, baseline)
            self.assertEqual((portal / 'evidence/failure.png').read_bytes(), b'somebody else, before this run')

    def test_only_the_known_capture_is_retired_other_untracked_files_are_preserved(self):
        with tempfile.TemporaryDirectory() as folder:
            portal, git, _ = make_portal(folder)
            (portal / 'evidence/operator-notes.txt').write_text('preexisting, not ours')
            (portal / 'evidence/history').mkdir()
            (portal / 'evidence/history/old.png').write_bytes(b'historical')
            baseline = browser.owner_evidence_baseline(portal)
            (portal / 'evidence/unknown-new.png').write_bytes(b'created during the run, unknown name')
            (portal / 'evidence/failure.png').write_bytes(b'known capture')
            browser.read_owner_result(portal, baseline)
            self.assertFalse((portal / 'evidence/failure.png').exists())
            for kept in ('operator-notes.txt', 'unknown-new.png', 'history/old.png'):
                self.assertTrue((portal / 'evidence' / kept).exists(), kept)

    def test_a_link_in_place_of_the_capture_is_preserved(self):
        with tempfile.TemporaryDirectory() as folder:
            portal, git, _ = make_portal(folder)
            target = Path(folder) / 'outside.txt'
            target.write_text('outside the snapshot')
            baseline = browser.owner_evidence_baseline(portal)
            try:
                os.symlink(target, portal / 'evidence/failure.png')
            except (OSError, NotImplementedError):
                self.skipTest('symbolic links are not available to this account')
            browser.read_owner_result(portal, baseline)
            self.assertTrue((portal / 'evidence/failure.png').is_symlink())
            self.assertEqual(target.read_text(), 'outside the snapshot')

    def test_a_link_is_never_removed_even_where_real_links_are_unavailable(self):
        # Same decision as above, with the link detection forced, for accounts that cannot create symlinks.
        with tempfile.TemporaryDirectory() as folder:
            portal, git, _ = make_portal(folder)
            baseline = browser.owner_evidence_baseline(portal)
            (portal / 'evidence/failure.png').write_bytes(b'stands in for a link')
            with unittest.mock.patch.object(Path, 'is_symlink', lambda self: self.name == 'failure.png'):
                browser.retire_new_captures(portal, baseline)
            self.assertTrue((portal / 'evidence/failure.png').exists())

    def test_a_directory_in_place_of_the_capture_is_preserved(self):
        with tempfile.TemporaryDirectory() as folder:
            portal, git, _ = make_portal(folder)
            baseline = browser.owner_evidence_baseline(portal)
            (portal / 'evidence/failure.png').mkdir()
            (portal / 'evidence/failure.png/inner.txt').write_text('kept')
            browser.read_owner_result(portal, baseline)
            self.assertTrue((portal / 'evidence/failure.png/inner.txt').exists())


class OwnerResultProvenanceTest(unittest.TestCase):
    def read(self, mutate):
        with tempfile.TemporaryDirectory() as folder:
            portal, git, revision = make_portal(folder)
            baseline = browser.owner_evidence_baseline(portal)
            mutate(portal)
            result = browser.read_owner_result(portal, baseline)
            self.assertEqual(git('status', '--porcelain'), '')
            return result

    def test_an_unchanged_tracked_result_is_not_published_as_a_new_result(self):
        self.assertIsNone(self.read(lambda portal: None))

    def test_a_deleted_result_is_not_produced_and_does_not_raise(self):
        self.assertIsNone(self.read(lambda portal: (portal / 'evidence/browser-result.json').unlink()))

    def test_an_invalid_result_is_not_produced_and_does_not_raise(self):
        self.assertIsNone(self.read(lambda portal: (portal / 'evidence/browser-result.json').write_text('{broken')))

    def test_a_result_that_is_not_an_object_is_not_produced(self):
        self.assertIsNone(self.read(lambda portal: (portal / 'evidence/browser-result.json').write_text('["PASS"]')))

    def test_the_capture_is_retired_even_when_the_result_is_missing_or_invalid(self):
        def mutate(portal):
            (portal / 'evidence/browser-result.json').write_text('not json at all')
            (portal / 'evidence/failure.png').write_bytes(b'capture')
        self.assertIsNone(self.read(mutate))


class RunOwnerTest(unittest.TestCase):
    """The npm/Node phases with an injected runner: the restore and the private directory always run."""
    SOURCE = 'generated owner script\n'

    def runner(self, portal, node=None, npm=None):
        calls = []

        def run(argv, **kwargs):
            calls.append(argv)
            if argv[0] == 'npm':
                if npm:
                    raise npm
                return subprocess.CompletedProcess(argv, 0)
            self.assertTrue((portal / '.acceptance/infra-acceptance.mjs').exists())
            if node:
                return node(argv)
            return subprocess.CompletedProcess(argv, 0)
        run.calls = calls
        return run

    def test_a_passing_run_returns_its_result_and_leaves_a_clean_snapshot(self):
        with tempfile.TemporaryDirectory() as folder:
            portal, git, revision = make_portal(folder)

            def node(argv):
                (portal / 'evidence/browser-result.json').write_text(json.dumps({'status': 'PASS'}))
                return subprocess.CompletedProcess(argv, 0)
            completed, evidence = browser.run_owner(portal, self.SOURCE, runner=self.runner(portal, node=node))
            self.assertEqual((completed.returncode, evidence), (0, {'status': 'PASS'}))
            self.assertFalse((portal / '.acceptance').exists())
            browser.local.verify_snapshot(portal, revision)

    def test_a_failing_run_retires_its_capture_and_the_next_snapshot_check_passes(self):
        with tempfile.TemporaryDirectory() as folder:
            portal, git, revision = make_portal(folder)

            def node(argv):
                (portal / 'evidence/browser-result.json').write_text(json.dumps({'status': 'FAIL', 'reason': 'x'}))
                (portal / 'evidence/failure.png').write_bytes(b'capture')
                return subprocess.CompletedProcess(argv, 1)
            completed, evidence = browser.run_owner(portal, self.SOURCE, runner=self.runner(portal, node=node))
            self.assertEqual((completed.returncode, evidence['status']), (1, 'FAIL'))
            browser.local.verify_snapshot(portal, revision)

    def test_npm_failure_is_the_error_reported_and_everything_is_restored(self):
        with tempfile.TemporaryDirectory() as folder:
            portal, git, revision = make_portal(folder)
            failure = subprocess.CalledProcessError(1, ['npm', 'ci'])
            with self.assertRaises(subprocess.CalledProcessError) as caught:
                browser.run_owner(portal, self.SOURCE, runner=self.runner(portal, npm=failure))
            self.assertIs(caught.exception, failure)
            self.assertFalse((portal / '.acceptance').exists())
            browser.local.verify_snapshot(portal, revision)

    def test_a_node_timeout_with_residue_and_invalid_json_keeps_the_timeout_and_restores(self):
        with tempfile.TemporaryDirectory() as folder:
            portal, git, revision = make_portal(folder)
            timeout = subprocess.TimeoutExpired(['node'], 3600)

            def node(argv):
                (portal / 'evidence/browser-result.json').write_text('{partial')
                (portal / 'evidence/failure.png').write_bytes(b'capture')
                raise timeout
            with self.assertRaises(subprocess.TimeoutExpired) as caught:
                browser.run_owner(portal, self.SOURCE, runner=self.runner(portal, node=node))
            self.assertIs(caught.exception, timeout)
            self.assertFalse((portal / '.acceptance').exists())
            browser.local.verify_snapshot(portal, revision)

    def test_a_node_exit_without_a_result_file_is_reported_as_not_produced(self):
        with tempfile.TemporaryDirectory() as folder:
            portal, git, revision = make_portal(folder)

            def node(argv):
                (portal / 'evidence/browser-result.json').unlink()
                return subprocess.CompletedProcess(argv, 1)
            completed, evidence = browser.run_owner(portal, self.SOURCE, runner=self.runner(portal, node=node))
            self.assertEqual(completed.returncode, 1)
            self.assertIsNone(evidence)
            browser.local.verify_snapshot(portal, revision)

    def test_a_failed_restore_never_hides_the_earlier_failure_and_the_private_directory_still_goes(self):
        with tempfile.TemporaryDirectory() as folder:
            portal, git, _ = make_portal(folder)
            failure = subprocess.CalledProcessError(1, ['npm', 'ci'])
            original = browser.read_owner_result
            browser.read_owner_result = lambda *args: (_ for _ in ()).throw(browser.local.Blocked('git unavailable'))
            try:
                with self.assertRaises(subprocess.CalledProcessError) as caught:
                    browser.run_owner(portal, self.SOURCE, runner=self.runner(portal, npm=failure))
            finally:
                browser.read_owner_result = original
            self.assertIs(caught.exception, failure)
            self.assertFalse((portal / '.acceptance').exists())

    def test_a_failed_restore_after_a_clean_run_is_reported_and_the_private_directory_still_goes(self):
        with tempfile.TemporaryDirectory() as folder:
            portal, git, _ = make_portal(folder)
            original = browser.read_owner_result
            browser.read_owner_result = lambda *args: (_ for _ in ()).throw(browser.local.Blocked('git unavailable'))
            try:
                with self.assertRaises(browser.local.Blocked):
                    browser.run_owner(portal, self.SOURCE, runner=self.runner(portal))
            finally:
                browser.read_owner_result = original
            self.assertFalse((portal / '.acceptance').exists())

    def test_the_failed_stage_is_kept_for_an_npm_failure_and_for_a_node_failure(self):
        for stage_failed, make in (('npm-ci', dict(npm=subprocess.CalledProcessError(1, ['npm', 'ci']))),
                                   ('browser-run', dict(node=lambda argv: (_ for _ in ()).throw(subprocess.TimeoutExpired(argv, 1))))):
            with tempfile.TemporaryDirectory() as folder:
                portal, git, _ = make_portal(folder)
                stages = []
                with self.assertRaises((subprocess.CalledProcessError, subprocess.TimeoutExpired)):
                    browser.run_owner(portal, self.SOURCE, mark=stages.append, runner=self.runner(portal, **make))
                self.assertEqual(stages[-1], stage_failed)
                self.assertNotIn('result-read', stages)
                self.assertNotIn('cleanup', stages)

    def test_stages_of_a_clean_run_end_with_result_read_then_cleanup(self):
        with tempfile.TemporaryDirectory() as folder:
            portal, git, _ = make_portal(folder)
            stages = []
            browser.run_owner(portal, self.SOURCE, mark=stages.append, runner=self.runner(portal))
            self.assertEqual(stages, ['npm-ci', 'browser-run', 'result-read', 'cleanup'])

    def with_failing(self, name, error, body):
        original = getattr(browser, name)

        def failing(*args, **kwargs):
            raise error
        setattr(browser, name, failing)
        try:
            return body()
        finally:
            setattr(browser, name, original)

    def test_a_failed_discard_never_hides_the_earlier_failure_and_is_noted(self):
        with tempfile.TemporaryDirectory() as folder:
            portal, git, revision = make_portal(folder)
            failure = subprocess.CalledProcessError(1, ['npm', 'ci'])
            notes, stages = [], []

            def body():
                with self.assertRaises(subprocess.CalledProcessError) as caught:
                    browser.run_owner(portal, self.SOURCE, mark=stages.append, note=notes.append,
                                      runner=self.runner(portal, npm=failure))
                self.assertIs(caught.exception, failure)
            self.with_failing('discard_private_directory', OSError('cannot remove ' + SENTINEL), body)
            self.assertEqual(notes, ['discard-failed'])
            self.assertEqual(stages[-1], 'npm-ci')
            self.assertTrue((portal / '.acceptance/infra-acceptance.mjs').exists())  # the leftover is not pretended away
            browser.discard_private_directory(portal)
            browser.local.verify_snapshot(portal, revision)

    def test_a_failed_restore_and_a_failed_discard_together_keep_the_original_and_note_both(self):
        with tempfile.TemporaryDirectory() as folder:
            portal, git, _ = make_portal(folder)
            failure = subprocess.TimeoutExpired(['node'], 3600)
            notes = []

            def node(argv):
                raise failure

            def body():
                def inner():
                    with self.assertRaises(subprocess.TimeoutExpired) as caught:
                        browser.run_owner(portal, self.SOURCE, note=notes.append, runner=self.runner(portal, node=node))
                    self.assertIs(caught.exception, failure)
                self.with_failing('discard_private_directory', OSError('x'), inner)
            self.with_failing('read_owner_result', browser.local.Blocked('git unavailable'), body)
            self.assertEqual(notes, ['restore-failed', 'discard-failed'])

    def test_a_failed_discard_after_a_clean_run_is_reported_at_the_cleanup_stage(self):
        with tempfile.TemporaryDirectory() as folder:
            portal, git, _ = make_portal(folder)
            stages, notes = [], []
            error = OSError('cannot remove')

            def body():
                with self.assertRaises(OSError) as caught:
                    browser.run_owner(portal, self.SOURCE, mark=stages.append, note=notes.append, runner=self.runner(portal))
                self.assertIs(caught.exception, error)
            self.with_failing('discard_private_directory', error, body)
            self.assertEqual(stages[-1], 'cleanup')
            self.assertEqual(notes, [])

    def test_a_read_or_restore_failure_after_a_clean_run_is_the_error_at_the_result_read_stage(self):
        with tempfile.TemporaryDirectory() as folder:
            portal, git, _ = make_portal(folder)
            stages, notes = [], []
            error = browser.local.Blocked('git unavailable')

            def body():
                with self.assertRaises(browser.local.Blocked) as caught:
                    browser.run_owner(portal, self.SOURCE, mark=stages.append, note=notes.append, runner=self.runner(portal))
                self.assertIs(caught.exception, error)
            self.with_failing('read_owner_result', error, body)
            self.assertEqual(stages, ['npm-ci', 'browser-run', 'result-read'])
            self.assertEqual(notes, [])
            self.assertFalse((portal / '.acceptance').exists())

    def test_a_read_failure_followed_by_a_discard_failure_keeps_the_first_error_and_stage(self):
        with tempfile.TemporaryDirectory() as folder:
            portal, git, _ = make_portal(folder)
            stages, notes = [], []
            first = browser.local.Blocked('git unavailable')

            def body():
                def inner():
                    with self.assertRaises(browser.local.Blocked) as caught:
                        browser.run_owner(portal, self.SOURCE, mark=stages.append, note=notes.append,
                                          runner=self.runner(portal))
                    self.assertIs(caught.exception, first)
                self.with_failing('discard_private_directory', OSError('cannot remove'), inner)
            self.with_failing('read_owner_result', first, body)
            self.assertEqual(stages[-1], 'result-read')
            self.assertNotIn('cleanup', stages)
            self.assertEqual(notes, ['discard-failed'])


class PublicRecordTest(unittest.TestCase):
    PINS = {'synkro-customers-portal': 'a' * 40}
    BASE = {'revisions': PINS, 'imageIds': {}, 'checks': {'customersWarmOutage': {'status': 502}},
            'status': 'FAIL', 'cleanup': 'PASS', 'scope': 'real'}

    def test_a_known_failure_is_published_as_closed_values_only(self):
        evidence = dict(self.BASE, reason="expect(locator).toBeVisible() failed\n\nLocator: getByRole('button', { name: 'Reintentar módulo' })\n"
                                          'Expected: visible\nTimeout: 5000ms\nError: element(s) not found ' + SENTINEL)
        record = browser.public_result('r' * 40, evidence)
        self.assertNotIn('reason', record)
        self.assertEqual(record['failure'], {'category': 'expectation-timeout', 'targets': ['retry-module-button']})
        self.assertNotIn(SENTINEL, json.dumps(record))

    def test_no_part_of_the_owner_text_is_published_even_when_it_is_short_and_harmless_looking(self):
        # An allowlist of characters, a short length and a word blacklist cannot make arbitrary owner text safe:
        # a four-digit code or a person's name passes all three. Only closed values may leave this module.
        for reason in ('clave 7319', 'pin 42', 'Cliente Juan Pérez 1234', 'Error: login failed with ' + SENTINEL,
                       'Error: token=' + 'ab12cd34' * 6, 'Locator: Bearer eyJhbGciOiJSUzI1NiJ9', 'Error: password is wrong',
                       'Error: ' + 'x' * 400, "Locator: getByText('clave 7319')\nTimeout 5000ms exceeded"):
            failure = browser.public_result('r' * 40, dict(self.BASE, reason=reason))['failure']
            self.assertEqual(set(failure), {'category', 'targets'}, reason)
            self.assertIn(failure['category'], browser.FAILURE_CATEGORIES)
            self.assertTrue(set(failure['targets']) <= set(browser.FAILURE_TARGETS))
            serialized = json.dumps(failure)
            for fragment in ('7319', 'clave', 'Juan', 'rez', 'pin', SENTINEL, 'ab12cd34', 'eyJhbGci', 'password'):
                self.assertNotIn(fragment, serialized, reason)

    def test_targets_are_matched_against_a_fixed_list_not_copied(self):
        reason = ('Timeout 30000ms exceeded.\nwaiting for getByText(\'Este módulo no está disponible en este momento.\')\n'
                  "getByRole('button', { name: 'Reintentar módulo' })")
        self.assertEqual(browser.describe_failure(reason)['targets'], ['module-unavailable-message', 'retry-module-button'])
        self.assertEqual(browser.describe_failure('something else')['targets'], [])

    def test_categories_are_a_closed_set(self):
        cases = {'Timeout 30000ms exceeded.\n=========================== logs': 'locator-timeout',
                 'Expected values to be strictly equal:\n\n502 !== 200': 'assertion',
                 'docker stop failed; sanitized diagnostic retained': 'docker-command',
                 'fetch failed': 'network',
                 'page.reload: Target page, context or browser has been closed': 'browser-closed',
                 'something nobody classified': 'unclassified', '': 'unclassified'}
        for reason, expected in cases.items():
            self.assertEqual(browser.describe_failure(reason)['category'], expected, reason)
        self.assertEqual(browser.describe_failure(None)['category'], 'unclassified')
        self.assertEqual(browser.describe_failure(['not text'])['category'], 'unclassified')

    def test_a_passing_result_carries_no_failure_block(self):
        record = browser.public_result('r' * 40, dict(self.BASE, status='PASS'))
        self.assertNotIn('failure', record)

    def test_a_result_the_attempt_did_not_produce_is_labelled_and_carries_no_old_content(self):
        record = browser.unproduced_result('r' * 40, 'npm-ci', subprocess.CalledProcessError(1, ['npm', 'ci', SENTINEL]))
        self.assertNotIn('secondary', record)
        self.assertEqual((record['status'], record['failure']['stage'], record['failure']['category']),
                         ('NOT PRODUCED', 'npm-ci', 'process-exit'))
        self.assertNotIn(SENTINEL, json.dumps(record))
        self.assertNotIn('checks', record)
        for error, category in ((subprocess.TimeoutExpired(['node'], 1), 'timeout'), (OSError('x'), 'error')):
            self.assertEqual(browser.unproduced_result('r' * 40, 'browser-run', error)['failure']['category'], category)
        self.assertEqual(browser.unproduced_result('r' * 40, 'result-read', None)['failure']['category'], 'no-result')

    def test_secondary_cleanup_failures_are_published_only_as_closed_names(self):
        record = browser.unproduced_result('r' * 40, 'npm-ci', subprocess.CalledProcessError(1, ['npm']),
                                           notes=['discard-failed', 'restore-failed', 'discard-failed'])
        self.assertEqual(record['secondary'], ['discard-failed', 'restore-failed'])
        with self.assertRaises(ValueError):
            browser.unproduced_result('r' * 40, 'npm-ci', None, notes=['/some/path ' + SENTINEL])


if __name__ == '__main__':
    unittest.main()
