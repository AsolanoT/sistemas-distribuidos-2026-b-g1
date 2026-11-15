"""Evidence export and resource retirement for the isolated runner.

Pure of Docker: every engine interaction is an injected callable, so the behaviour is unit-testable.
Only fixed categories ever leave this module; file contents and raw runner output never do.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tests'))
import sales_browser_support as privacy  # noqa: E402

# Suites that write their own result file; a PASSED suite must have its file exported.
RESULT_FILES = {
    'composition-model': 'composition-model-result.json',
    'full-platform-acceptance': 'full-root-result.json',
    'customers-real-browser': 'customers-browser-result.json',
    'sales-registration-browser': 'sales-registration-browser-result.json',
    'inf06-sales-persistence': 'inf06-sales-persistence-result.json',
    'inf06-review': 'inf06-review-root-result.json',
}
REQUIRED = ('manifest.json', 'report.md')
COPIED = REQUIRED + tuple(RESULT_FILES.values())
MAX_BYTES = 2 * 1024 * 1024
EVIDENCE_LINE = re.compile(r'^Evidence: /workspace/evidence/(run-[0-9a-f]{32})$')
# Exact key names that carry private diagnostics or secrets; published safe summaries are not among them.
FORBIDDEN_KEY = re.compile(r'(?i)^(debug\w*|\w*_debug|raw\w*|stdout|stderr|traceback|logs?|diagnostics?|token|\w*_token|'
                           r'password|\w*_password|secret|\w*_secret|authorization|private_?key)$')


class ExportFailure(Exception):
    """Carries only a fixed category."""
    def __init__(self, category):
        super().__init__(category)
        self.category = category


def evidence_id(raw_path):
    """The one canonical `Evidence:` identifier printed by the inner verifier; nothing else is read out."""
    lines = []
    with Path(raw_path).open('rb') as stream:
        for line in stream:
            if line.startswith(b'Evidence:'):
                lines.append(line.decode('utf-8', errors='replace').rstrip('\r\n'))
    if not lines:
        raise ExportFailure('evidence-line-missing')
    identifiers = set()
    for line in lines:
        found = EVIDENCE_LINE.fullmatch(line)
        if not found:
            raise ExportFailure('evidence-path-invalid')
        identifiers.add(found.group(1))
    if len(identifiers) != 1:
        raise ExportFailure('evidence-id-ambiguous')
    return identifiers.pop()


def _scan(value):
    if isinstance(value, dict):
        for key, item in value.items():
            if FORBIDDEN_KEY.match(str(key)):
                raise ExportFailure('privacy-violation')
            _scan(item)
    elif isinstance(value, list):
        for item in value:
            _scan(item)
    elif isinstance(value, str) and privacy.contains_sensitive(value):
        raise ExportFailure('privacy-violation')


def _read(path):
    if not path.is_file() or path.is_symlink() or path.stat().st_size > MAX_BYTES:
        raise ExportFailure('copy-failed')
    return path.read_bytes()


def _stage(copy, runner, inner_id, staging, name):
    destination = staging / name
    try:
        code = copy('/workspace/evidence/' + inner_id + '/' + name, str(destination))
    except (OSError, subprocess.SubprocessError):
        code = 1
    if code != 0:
        destination.unlink(missing_ok=True)
        return None
    return destination


def _validated(path, name, root_revision):
    data = _read(path)
    try:
        text = data.decode('utf-8')
    except UnicodeDecodeError:
        raise ExportFailure('manifest-invalid') from None
    if name.endswith('.json'):
        try:
            value = json.loads(text)
        except ValueError:
            raise ExportFailure('manifest-invalid') from None
        if not isinstance(value, dict):
            raise ExportFailure('manifest-invalid')
        _scan(value)
        if value.get('root_sha') != root_revision:
            raise ExportFailure('root-mismatch')
        return value
    _scan(text)
    return None


def export_evidence(copy, runner, inner_id, staging, final, *, root_revision, lock_sha256, scope, runner_exit_code):
    """Copy the fixed allowlist from the stopped runner into staging, validate it, then publish it.

    `copy(source, destination)` returns the exit status of `docker cp`. Nothing reaches `final` unless every
    mandatory file was copied and every copied file passed validation.
    """
    if not re.fullmatch(r'run-[0-9a-f]{32}', inner_id):
        raise ExportFailure('evidence-path-invalid')
    staging, final = Path(staging), Path(final)
    staging.mkdir(parents=True, exist_ok=True)
    staged, optional_missing = [], []
    # A run gets a fresh staging directory. Never publish, follow or remove pre-existing entries.
    if any(staging.iterdir()):
        raise ExportFailure('staging-not-empty')
    try:
        for name in REQUIRED:
            if _stage(copy, runner, inner_id, staging, name) is None:
                raise ExportFailure('copy-failed')
        manifest = _validated(staging / 'manifest.json', 'manifest.json', root_revision)
        _validated(staging / 'report.md', 'report.md', root_revision)
        if (manifest.get('run_id') != inner_id or manifest.get('scope') != scope or manifest.get('format') != 1
                or not isinstance(manifest.get('suites'), list)):
            raise ExportFailure('manifest-invalid')
        if manifest.get('lock_sha256') != lock_sha256:
            raise ExportFailure('lock-mismatch')
        if runner_exit_code is not None and manifest.get('exit_code') != runner_exit_code:
            raise ExportFailure('exit-mismatch')
        passed = {row.get('name') for row in manifest['suites'] if isinstance(row, dict) and row.get('status') == 'PASSED'}
        for suite, name in RESULT_FILES.items():
            path = _stage(copy, runner, inner_id, staging, name)
            if path is None:
                if suite in passed:
                    raise ExportFailure('required-result-missing')
                optional_missing.append(name)
                continue
            _validated(path, name, root_revision)
        staged = sorted(name for name in COPIED if (staging / name).is_file())
        if {path.name for path in staging.iterdir()} != set(staged):
            raise ExportFailure('staging-unexpected-entry')
        for name in staged:
            os.replace(staging / name, final / name)
    finally:
        for path in staging.glob('*'):
            if path.is_file() and not path.is_symlink() and path.name in COPIED:
                path.unlink()
    return {'copied': staged, 'optional_missing': optional_missing,
            'manifest_sha256': hashlib.sha256((final / 'manifest.json').read_bytes()).hexdigest()}


def final_exit_code(result):
    """A failed export or cleanup is never success, even when the inner verifier exited zero."""
    inner = result.get('runner_exit_code')
    if result.get('outer_cleanup') != 'PASSED' or inner is None:
        return 1
    if result.get('export', {}).get('status') != 'PASSED':
        return inner or 1
    return inner


def retire_resources(docker, owner, containers, volumes, network, network_created):
    """Remove only resources labelled for this execution, attempting every one; returns failure categories."""
    failures = []

    def attempt(category, *command):
        try:
            return docker(*command)
        except (OSError, subprocess.SubprocessError, ValueError):
            failures.append(category)
            return None

    for name in reversed(containers):
        found = attempt('container-ownership', 'inspect', name)
        if found is None:
            continue
        try:
            owned = is_owned(json.loads(found)[0]['Config']['Labels'], owner)
        except (ValueError, KeyError, IndexError, TypeError, AttributeError):
            owned = False
        if not owned:
            failures.append('container-ownership')
            continue
        attempt('container-remove', 'rm', '-f', name)
    for name in reversed(volumes):
        found = attempt('volume-ownership', 'volume', 'inspect', name)
        if found is None:
            continue
        try:
            owned = is_owned(json.loads(found)[0]['Labels'], owner)
        except (ValueError, KeyError, IndexError, TypeError, AttributeError):
            owned = False
        if not owned:
            failures.append('volume-ownership')
            continue
        attempt('volume-remove', 'volume', 'rm', name)
    if network_created:
        found = attempt('network-ownership', 'network', 'inspect', network)
        if found is not None:
            try:
                item = json.loads(found)[0]
                owned = is_owned(item['Labels'], owner) and not item['Containers']
            except (ValueError, KeyError, IndexError, TypeError, AttributeError):
                owned = False
            if owned:
                attempt('network-remove', 'network', 'rm', network)
            else:
                failures.append('network-ownership')
    return failures


def is_owned(labels, owner):
    return bool(labels and labels.get('synkro.execution') == owner and labels.get('synkro.disposable') == 'true')


def retire_image(docker, owner, image, expected_id):
    """Retire the image built by this run; inspect/removal failures stay visible."""
    try:
        item = json.loads(docker('image', 'inspect', image))[0]
        if not is_owned(item['Config']['Labels'], owner) or (expected_id and item['Id'] != expected_id):
            return ['image-ownership']
        docker('image', 'rm', image, timeout=120)
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, IndexError, TypeError):
        return ['image-remove']
    return []
