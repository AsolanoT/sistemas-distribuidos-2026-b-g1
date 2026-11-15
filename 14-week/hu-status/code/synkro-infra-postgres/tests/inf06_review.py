"""HU-INF-06 local persistent review entry point.

Runs the same disposable full-root fixture as tests/full_composition.py and tests/worker_real_acceptance.py
(after_healthy), but instead of asserting a scenario it hands a human reviewer a verified login to a
brand-new, owned fixture and then waits for the operator's own STOP signal before letting the fixture's
existing teardown run. It is a review session, never an automatic PASS of the full verifier: nothing here
asserts an acceptance criterion, and the full-root fixture's cleanup always runs in its own `finally` once
this extension returns, exactly as it does for every other extension.

It never resets or reads an existing administrator: the admin here is the one `full_composition.execute`
always creates fresh for its own new, disposable project (never a shared or previously destroyed fixture).
"""
import argparse
import json
import os
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tests'))
sys.path.insert(0, str(ROOT / 'scripts'))
import full_composition
from full_composition import owner_guard
import operations as ops  # noqa: E402
from worker_real_acceptance import HttpApi  # noqa: E402

PRIVATE_ACCESS = 'inf06-review-access.json'  # PRIVATE: email/password, mode 0600; never published as evidence
PUBLIC_READY = 'inf06-review-ready.json'     # PUBLIC marker: status only, no credentials
STOP_FILE = 'inf06-review.stop'              # operator-created signal, scoped to this one run's own folder
DEFAULT_MAX_WAIT_SECONDS = 6 * 60 * 60
POLL_SECONDS = 2


class ReviewError(Exception):
    """Carries only a fixed category; never a body, a token or a raw exception message."""
    def __init__(self, category):
        super().__init__(category)
        self.category = category


def validate_login(api, email, password):
    code, body = api.call('POST', '/api/v1/auth/login', body={'email': email, 'password': password})
    if code != 200 or not isinstance(body, dict) or not body.get('accessToken'):
        raise ReviewError('review-login-failed')


def wait_for_stop(stop_path, *, clock, sleep, max_wait_seconds):
    """Bounded wait for the operator's own STOP file; never indefinite, never a generic keep-all flag."""
    deadline = clock() + max_wait_seconds
    while not stop_path.exists():
        if clock() >= deadline:
            return 'timeout'
        sleep(POLL_SECONDS)
    return 'stop-file'


def handoff_paths(context, private_path, display_origin):
    """Everything an external operator needs to find the private file and signal STOP; never a credential."""
    return {'folder': str(context.folder), 'private_access': str(private_path),
            'ready_marker': str(context.folder / PUBLIC_READY), 'stop_file': str(context.folder / STOP_FILE),
            'origin': display_origin, 'project': context.project}


def build_callback(max_wait_seconds=DEFAULT_MAX_WAIT_SECONDS, *, origin=None, api=None, clock=time.monotonic,
                   sleep=time.sleep, announce=lambda paths: print('INF06-REVIEW-READY ' + json.dumps(paths), flush=True)):
    """The after_healthy extension: verify login, hand off a private credential file and a credential-free
    public READY marker, announce only the paths (never the credentials) for an external operator to find,
    then wait for STOP before returning control to the fixture's existing teardown.

    `origin` is the externally published loopback address a human reviewer actually opens (e.g.
    `http://127.0.0.1:17773`), supplied by the launcher that also widens the fixture's CORS to accept it
    (see `full_composition.cors_origins`). Without it, the fixture's own internal origin is shown instead —
    correct for an in-process caller, not for a human behind a remapped port."""
    def callback(context):
        try:
            validate_login(api or HttpApi(), context.admin_email, context.admin_password)
            display_origin = origin or context.origin
            private_path = context.folder / PRIVATE_ACCESS
            private_path.write_text(json.dumps({'email': context.admin_email, 'password': context.admin_password,
                                                'origin': display_origin}), encoding='utf-8')
            os.chmod(private_path, 0o600)
            (context.folder / PUBLIC_READY).write_text(json.dumps(
                {'ready': True, 'login_verified': True, 'origin': display_origin, 'project': context.project}),
                encoding='utf-8')
            announce(handoff_paths(context, private_path, display_origin))
            stopped_by = wait_for_stop(context.folder / STOP_FILE, clock=clock, sleep=sleep, max_wait_seconds=max_wait_seconds)
        except ReviewError as error:
            raise ops.Failure('inf06 review failed: ' + error.category) from None
        return {'inf06_review': {'ready': True, 'login_verified': True, 'stopped_by': stopped_by}}
    return callback


callback = build_callback()  # default-configured; directly usable as full_composition.execute's after_healthy


def execute(max_wait_seconds=DEFAULT_MAX_WAIT_SECONDS, origin=None):
    owner_guard(ROOT)
    full_composition.execute(after_healthy=build_callback(max_wait_seconds, origin=origin),
                             result_name='inf06-review-root-result.json', extra_cors_origin=origin)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--max-wait-seconds', type=int, default=DEFAULT_MAX_WAIT_SECONDS,
                        help='Bounded wait for the operator STOP file; this is a review session, not a kept-alive fixture.')
    parser.add_argument('--origin', default=None,
                        help='Externally published loopback origin a reviewer will open; also widens CORS to accept it.')
    args = parser.parse_args(argv)
    try:
        execute(args.max_wait_seconds, args.origin)
    except ops.Failure as error:
        print('FAIL inf06 review: ' + str(error), file=sys.stderr)
        return 1
    print('INF-06 review session ended; the fixture\'s own cleanup ran')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
