"""Execute the owner's real browser acceptance against exact locked snapshots."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tests'))
from full_composition import discard_private_directory, owner_guard, private_directory
sys.path.insert(0, str(ROOT / 'scripts'))
import verify_local as local


def execute():
    run = owner_guard(ROOT)
    lock = json.loads((ROOT / 'dependencies.lock.json').read_text())
    pins = {e['name']: e['revision'] for e in lock['repositories']}
    names = ['synkro-customers-portal', 'synkro-front', 'synkro-customers-api', 'synkro-auth-api',
             'synkro-auth-db', 'synkro-customers-db', 'synkro-auth-portal', 'synkro-api-gateway',
             'synkro-sales-portal', 'synkro-products-portal']
    for name in names: local.verify_snapshot(ROOT.parent / name, pins[name])
    customers = ROOT.parent / 'synkro-customers-portal'
    source = (customers / 'scripts/acceptance.mjs').read_text()
    anchor = "ref=['synkro-customers-portal','synkro-front'].includes(name)?'HEAD':'origin/develop'"
    if source.count(anchor) != 1: raise RuntimeError('Owning acceptance anchor drift; no substitution')
    source = ready_database(source.replace(anchor, "ref='HEAD'", 1))
    source = host_logout(source, sidebar=(ROOT.parent / 'synkro-front/src/layout/Sidebar.tsx').is_file())
    stage, notes = ['prepare'], []
    try:
        result, evidence = run_owner(customers, source, mark=stage.append, note=notes.append)
    except BaseException as error:
        (run / 'customers-browser-result.json').write_text(
            json.dumps(unproduced_result(local.git(ROOT, 'rev-parse', 'HEAD'), stage[-1], error, notes), indent=2))
        raise
    root_sha = local.git(ROOT, 'rev-parse', 'HEAD')
    if evidence is None:
        (run / 'customers-browser-result.json').write_text(
            json.dumps(unproduced_result(root_sha, 'result-read', None), indent=2))
        raise RuntimeError('Owning real browser acceptance produced no result; raw diagnostics suppressed')
    safe = public_result(root_sha, evidence)
    if safe['revisions'] != {name: pins[name] for name in names}:
        raise RuntimeError('Browser suite executed an unexpected revision')
    (run / 'customers-browser-result.json').write_text(json.dumps(safe, indent=2))
    if result.returncode or safe['status'] != 'PASS' or safe['cleanup'] != 'PASS':
        raise RuntimeError('Owning real browser acceptance/cleanup failed; raw diagnostics suppressed')
    print('PASS locked actual browser/Customers/API/Auth/Gateway contract, role permissions, replay, outage and recovery')


def run_owner(customers, source, mark=lambda stage: None, runner=subprocess.run, note=lambda name: None):
    """Run `npm ci` and the owner's script; return (completed process, owner result or None).

    Whatever happens, the tracked evidence is restored, the capture this attempt created is retired and the
    private generated directory is removed. The first failure of any stage is the one that propagates, and `mark`
    keeps naming the stage that failed: `result-read` and `cleanup` are marked only while nothing failed before.
    A later failed restore or discard never replaces it; it is reported to `note` as a closed name.
    """
    baseline = owner_evidence_baseline(customers)
    generated = private_directory(customers) / 'infra-acceptance.mjs'
    pending = None
    completed = None
    try:
        generated.write_text(source)
        os.chmod(generated, 0o600)
        mark('npm-ci')
        runner(['npm', 'ci'], cwd=customers, check=True, timeout=600)
        mark('browser-run')
        completed = runner([os.environ.get('SYNKRO_NODE', 'node'), str(generated)], cwd=customers, timeout=3600)
    except BaseException as error:
        pending = error
        raise
    finally:
        evidence = None
        first = pending  # the first failure of any stage is the one reported
        if pending is None:
            mark('result-read')
        try:
            evidence = read_owner_result(customers, baseline)
        except Exception as error:
            if first is None:
                first = error
            else:
                note('restore-failed')
        if first is None:
            mark('cleanup')
        try:
            discard_private_directory(customers)
        except Exception:
            if first is None:
                raise
            note('discard-failed')
        if first is not pending:
            raise first
    return completed, evidence


def host_logout(source, *, sidebar):
    """Preserve owner assertions while following the locked Host's real logout controls."""
    if not sidebar:
        return source
    anchor = "await page.getByRole('button',{name:'Cerrar sesión'}).click();"
    if source.count(anchor) != 3:
        raise RuntimeError('Owning logout anchors drifted; no substitution')
    current = (
        "await page.getByRole('button', { name: /^Menú de cuenta de / }).click();"
        "await page.getByRole('menuitem', { name: 'Cerrar sesión', exact: true }).click();"
    )
    return source.replace(anchor, current)


def ready_database(source):
    # TCP readiness starts only with the real server, after POSTGRES_DB is created.
    anchor = "'pg_isready','-U','postgres'"
    if source.count(anchor) != 1: raise RuntimeError('Owning acceptance readiness anchor drift; no substitution')
    return source.replace(anchor, "'pg_isready','-h','127.0.0.1','-U','postgres','-d','synkro'", 1)


# The owner writes this capture only when its run fails; it is neither tracked nor ignored in the pinned snapshot.
OWNER_CAPTURES = ('failure.png',)
OWNER_RESULT = 'evidence/browser-result.json'


def result_fingerprint(customers):
    path = Path(customers) / OWNER_RESULT
    try:
        return os.stat(path).st_mtime_ns, hashlib.sha256(path.read_bytes()).hexdigest()
    except OSError:
        return None


def owner_evidence_baseline(customers):
    """What exists before the owner runs, so later artifacts can be attributed to this attempt (never followed through links)."""
    evidence = Path(customers) / 'evidence'
    return {'captures': {name: os.path.lexists(evidence / name) for name in OWNER_CAPTURES},
            'result': result_fingerprint(customers)}


def read_owner_result(customers, baseline):
    """Return the owner's result for THIS attempt, or None when it did not produce a valid one; always restores."""
    try:
        if result_fingerprint(customers) == baseline['result']:
            return None  # the owner did not write it: the tracked content must not pass as a new result
        try:
            data = json.loads((Path(customers) / OWNER_RESULT).read_text())
        except (OSError, ValueError):
            return None
        return data if isinstance(data, dict) else None
    finally:
        # The owner tracks its result and screenshots under evidence/ and rewrites them on every run.
        try:
            local.git(customers, 'checkout', '--', 'evidence')
        finally:
            retire_new_captures(customers, baseline)


def retire_new_captures(customers, baseline):
    """Remove only a known capture that did not exist before and is a plain untracked, unignored file."""
    portal = Path(customers)
    evidence = portal / 'evidence'
    if evidence.is_symlink() or not evidence.is_dir():
        return
    for name in OWNER_CAPTURES:
        path = evidence / name
        relative = 'evidence/' + name
        if baseline['captures'].get(name, True) or path.is_symlink() or not path.is_file():
            continue
        if local.git(portal, 'status', '--porcelain', '--untracked-files=all', '--', relative) == '?? ' + relative:
            path.unlink()


FAILURE_CATEGORIES = ('expectation-timeout', 'locator-timeout', 'assertion', 'docker-command', 'network',
                      'browser-closed', 'unclassified')
FAILURE_PATTERNS = (
    ('expectation-timeout', r'expect\([^)]*\)\.\w+\(.*\).*failed[\s\S]*Timeout: \d+ms'),
    ('locator-timeout', r'Timeout \d+ms exceeded'),
    ('assertion', r'Expected values to be strictly equal|falsy value|did not match|deepEqual'),
    ('docker-command', r'^docker \w+ failed; sanitized diagnostic retained'),
    ('network', r'fetch failed|ECONNREFUSED|ECONNRESET|operation was aborted|AbortError'),
    ('browser-closed', r'has been closed|Target closed'),
)
# Fixed names for the owner's own fixed UI strings; the text is only matched, never copied.
FAILURE_TARGETS = {'module-unavailable-message': 'Este módulo no está disponible', 'retry-module-button': 'Reintentar módulo',
                   'customers-heading': "name: 'Clientes'"}


def describe_failure(reason):
    """Closed category and closed target names; no part of the owner's free-text reason is ever published."""
    text = reason if isinstance(reason, str) else ''
    category = next((name for name, pattern in FAILURE_PATTERNS if re.search(pattern, text)), 'unclassified')
    return {'category': category, 'targets': [name for name, fixed in FAILURE_TARGETS.items() if fixed in text]}


def public_result(root_sha, evidence):
    safe = {'root_sha': root_sha, 'revisions': evidence.get('revisions', {}), 'imageIds': evidence.get('imageIds', {}),
            'browserVersion': evidence.get('browserVersion'), 'checks': evidence.get('checks', {}),
            'status': evidence.get('status'), 'cleanup': evidence.get('cleanup'), 'scope': evidence.get('scope')}
    if safe['status'] != 'PASS':
        safe['failure'] = describe_failure(evidence.get('reason'))
    return safe


SECONDARY_FAILURES = ('restore-failed', 'discard-failed')


def unproduced_result(root_sha, stage, error, notes=()):
    category = ('no-result' if error is None else 'timeout' if isinstance(error, subprocess.TimeoutExpired)
                else 'process-exit' if isinstance(error, subprocess.CalledProcessError) else 'error')
    record = {'root_sha': root_sha, 'status': 'NOT PRODUCED', 'failure': {'stage': stage, 'category': category}}
    if notes:
        if not set(notes) <= set(SECONDARY_FAILURES):
            raise ValueError('Unknown secondary failure name')
        record['secondary'] = sorted(set(notes))
    return record


if __name__ == '__main__': execute()
