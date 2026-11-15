"""Run verify_local.py on an exclusive disposable Docker daemon.

The shared workstation daemon is never a test target: suites run against a
labelled docker:dind engine whose runner shares its network namespace and
volumes, so bind sources and loopback ports resolve identically. Only the
committed root revision and its locked owner snapshots are transferred.
"""
import argparse
import hashlib
import importlib.util
import json
import re
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import isolated_support as support  # noqa: E402
spec = importlib.util.spec_from_file_location('verify_local', ROOT / 'scripts/verify_local.py')
local = importlib.util.module_from_spec(spec)
spec.loader.exec_module(local)
sys.path.insert(0, str(ROOT / 'scripts'))
import inf06_launch  # noqa: E402
DAEMON_IMAGE = 'docker:29-dind'
REFERENCE = re.compile(r'''(?:image:\s*|FROM\s+(?:--platform=\S+\s+)?|['"])([a-z0-9][a-z0-9._/-]*:[A-Za-z0-9][A-Za-z0-9._-]*)''')


def public_images(layout):
    """Exact image references named by the snapshots' compose files, Dockerfiles and suites."""
    found = set()
    for path in layout.rglob('*'):
        if path.is_file() and (path.suffix in ('.yml', '.yaml', '.py', '.mjs') or 'Dockerfile' in path.name) \
                and not {'.git', 'node_modules', 'review_cut', 'isolated'} & set(path.parts):
            found.update(REFERENCE.findall(path.read_text(encoding='utf-8', errors='replace')))
    return sorted(name for name in found if '${' not in name and not name.startswith(('http', 'synkro')))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-workspace', type=Path, required=True)
    parser.add_argument('--root-revision', required=True)
    parser.add_argument('--scope', choices=('available', 'full'), required=True)
    parser.add_argument('--suite', action='append')
    parser.add_argument('--supplement', choices=inf06_launch.CHOICES)
    parser.add_argument('--timeout', type=int, default=9000)
    parser.add_argument('--cache-volume', help='Reuse this labelled engine data volume (build cache) across runs')
    parser.add_argument('--warm', action='store_true', help='Build owner Dockerfiles without deadline before the suites')
    args = parser.parse_args(argv)
    try:
        inf06_launch.validate(args.supplement, args.scope, args.suite)
    except ValueError as error:
        parser.error(str(error))
    if args.cache_volume and not re.fullmatch(r'synkro-isolated-cache-[a-z0-9-]+', args.cache_volume):
        parser.error('--cache-volume must be named synkro-isolated-cache-<name>')
    source = args.source_workspace.resolve()
    run = local.create_run(Path(tempfile.gettempdir()) / 'synkro-isolated')
    (run / '.tmp').mkdir()
    owner = run.name.removeprefix('run-')
    network = 'synkro-isolated-' + owner
    daemon, runner, image = network + '-daemon', network + '-runner', network + '-runner-image'
    labels = ['--label', 'synkro.execution=' + owner, '--label', 'synkro.disposable=true']
    env = local.child_environment(local.create_fixture_tmp(run))
    containers, volumes, created = [], [], False
    image_created = False
    result = {'outer_run_id': run.name, 'root_revision': args.root_revision, 'scope': args.scope,
              'selected_suites': args.suite or [], 'daemon_image': DAEMON_IMAGE, 'outer_cleanup': 'NOT RUN',
              'cache_volume': args.cache_volume}
    if args.supplement:
        result['supplement'] = args.supplement

    def docker(*command, timeout=180, **kwargs):
        return subprocess.run(['docker', *map(str, command)], capture_output=True, check=True,
                              timeout=timeout, env=env, **kwargs).stdout.decode().strip()
    try:
        layout = run / 'layout'
        local.snapshot(source / 'synkro-infra-postgres', layout / 'synkro-infra-postgres', args.root_revision, 'synkro-infra-postgres')
        lock = local.committed_lock(layout / 'synkro-infra-postgres', args.root_revision)
        for entry in local.validate_lock(json.loads(lock)):
            local.snapshot(source / entry['name'], layout / entry['name'], entry['revision'], entry['name'])
        docker('build', *labels, '-f', ROOT / 'tests/review_cut/Dockerfile', '-t', image, ROOT / 'tests/review_cut', timeout=1200)
        image_created = True
        result['runner_image_id'] = docker('image', 'inspect', '--format', '{{.Id}}', image)
        docker('network', 'create', *labels, network)
        created = True
        for suffix in ('workspace', 'fixtures', 'sources'):
            docker('volume', 'create', *labels, network + '-' + suffix)
            volumes.append(network + '-' + suffix)
        workspace, fixtures, sources = volumes
        if args.cache_volume:
            # A declared, persistent build cache: kept across runs and never removed here.
            found = subprocess.run(['docker', 'volume', 'inspect', '--format', '{{index .Labels "synkro.cache"}}', args.cache_volume],
                                   capture_output=True, env=env, timeout=30)
            if found.returncode:
                docker('volume', 'create', '--label', 'synkro.cache=' + args.cache_volume, '--label', 'synkro.disposable=true', args.cache_volume)
            elif found.stdout.decode().strip() != args.cache_volume:
                raise local.Invalid('Cache volume ownership label differs')
            data = args.cache_volume
        else:
            docker('volume', 'create', *labels, network + '-data')
            volumes.append(network + '-data')
            data = network + '-data'
        archive = run / '.tmp/snapshots.tar'
        with tarfile.open(archive, 'w') as output:
            output.add(layout, arcname='.')
        # docker cp instead of stdin: Docker Desktop may never deliver EOF to `run -i`.
        loader = network + '-loader'
        docker('create', '--name', loader, *labels, '--mount', f'type=volume,source={sources},target=/sources',
               image, 'tar', '-xf', '/tmp/snapshots.tar', '-C', '/sources')
        containers.append(loader)
        docker('cp', archive, loader + ':/tmp/snapshots.tar', timeout=600)
        # Wait for exit instead of attaching: Docker Desktop attaches can hang after exit.
        docker('start', loader)
        if docker('wait', loader, timeout=600) != '0':
            raise local.Invalid('Snapshot transfer into the isolated volume failed')
        archive.unlink()
        shared = ['--mount', f'type=volume,source={workspace},target=/workspace',
                  '--mount', f'type=volume,source={fixtures},target=/task-tmp',
                  '--mount', f'type=volume,source={sources},target=/sources,readonly']
        docker('run', '-d', '--privileged', '--name', daemon, '--network', network, *labels, '-e', 'DOCKER_TLS_CERTDIR=',
               *inf06_launch.published_ports(args.supplement),
               '--mount', f'type=volume,source={data},target=/var/lib/docker', *shared, DAEMON_IMAGE, '--tls=false')
        containers.append(daemon)
        for _ in range(60):
            if subprocess.run(['docker', 'exec', '-e', 'DOCKER_HOST=tcp://127.0.0.1:2375', daemon, 'docker', 'info'],
                              capture_output=True, timeout=15, env=env).returncode == 0:
                break
            time.sleep(1)
        else:
            raise local.Invalid('Isolated engine preparation deadline exceeded')
        result['daemon_version'] = docker('exec', '-e', 'DOCKER_HOST=tcp://127.0.0.1:2375', daemon,
                                          'docker', 'version', '--format', '{{.Server.Version}}')
        # Public images already on this machine are copied, not pulled: a cold
        # engine otherwise spends the suites' bounded deadlines on registry latency.
        # Identical image IDs are verified; anything absent is still pulled normally.
        local_images = {}
        for name in public_images(layout):
            found = subprocess.run(['docker', 'image', 'inspect', '--format', '{{.Id}} {{len .RepoDigests}}', name],
                                   capture_output=True, env=env, timeout=30)
            # Registry-pulled images only; a locally built image is never substituted.
            if found.returncode == 0 and found.stdout.split()[1] != b'0':
                local_images[name] = found.stdout.decode().split()[0]
        if local_images:
            bundle = run / '.tmp/images.tar'
            docker('image', 'save', '-o', bundle, *local_images, timeout=1800)
            # docker:dind mounts a tmpfs over /tmp at startup, hiding files copied there.
            docker('cp', bundle, daemon + ':/synkro-images.tar', timeout=1800)
            bundle.unlink()
            docker('exec', '-e', 'DOCKER_HOST=tcp://127.0.0.1:2375', daemon, 'docker', 'load', '-q', '-i', '/synkro-images.tar', timeout=1800)
            docker('exec', daemon, 'rm', '/synkro-images.tar')
            for name, identifier in local_images.items():
                if docker('exec', '-e', 'DOCKER_HOST=tcp://127.0.0.1:2375', daemon, 'docker', 'image', 'inspect',
                          '--format', '{{.Id}}', name) != identifier:
                    raise local.Invalid('Preloaded image identity differs')
        result['preloaded_images'] = local_images
        if args.warm:
            # Cache warm-up outside the suites' deadlines; suites still build with their own bounds.
            result['warm_builds'] = []
            for dockerfile in sorted(layout.glob('synkro-*/deploy/*Dockerfile')) + [layout / 'synkro-infra-postgres/tests/fixtures/regressions.Dockerfile']:
                context = dockerfile.parent if dockerfile.name == 'regressions.Dockerfile' else dockerfile.parents[1]
                inner = '/sources/' + dockerfile.relative_to(layout).as_posix()
                inner_context = '/sources/' + context.relative_to(layout).as_posix()
                portal = (context / 'package.json').is_file()
                for target in (['--target', 'build'], []) if portal else ([],):
                    started = time.monotonic()
                    built = subprocess.run(['docker', 'exec', '-e', 'DOCKER_HOST=tcp://127.0.0.1:2375', daemon, 'docker', 'build', '-q',
                                            *target, '-f', inner, inner_context], capture_output=True, env=env, timeout=7200)
                    result['warm_builds'].append({'dockerfile': inner, 'target': target[-1] if target else 'default',
                                                  'exit_code': built.returncode, 'seconds': round(time.monotonic() - started)})
        command = ['python', '/sources/synkro-infra-postgres/scripts/verify_local.py', '--source-workspace', '/sources',
                   '--root-revision', args.root_revision, '--scope', args.scope, '--output-parent', '/workspace/evidence']
        for name in args.suite or []:
            command += ['--suite', name]
        if args.supplement:
            command += ['--supplement', args.supplement]
        docker('create', '--name', runner, '--network', 'container:' + daemon, *labels, '-e', 'DOCKER_HOST=tcp://127.0.0.1:2375',
               '-e', 'TMPDIR=/task-tmp', *shared, '--workdir', '/workspace', image, *command)
        containers.append(runner)
        with (run / '.tmp/runner.raw').open('wb') as sink:
            result['runner_exit_code'] = subprocess.run(['docker', 'start', '-a', runner], stdout=sink, stderr=sink,
                                                        env=env, timeout=args.timeout).returncode
        # The stopped runner still serves its mounted evidence to `docker cp`; no auxiliary container lists the volume.
        try:
            inner = support.evidence_id(run / '.tmp/runner.raw')
            result['inner_run_id'] = inner

            def copy_status(source, destination):
                return subprocess.run(['docker', 'cp', runner + ':' + source, destination],
                                      capture_output=True, env=env, timeout=60).returncode
            exported = support.export_evidence(copy_status, runner, inner, run / '.tmp/export', run, root_revision=args.root_revision,
                                               lock_sha256=hashlib.sha256(lock).hexdigest(), scope=args.scope,
                                               runner_exit_code=result['runner_exit_code'])
            result['export'] = {'status': 'PASSED', 'files': exported['copied']}
        except support.ExportFailure as failure:
            result['export'] = {'status': 'FAILED', 'category': failure.category}
    finally:
        # A failed export never skips cleanup, and one failing resource never prevents the others from being retired.
        failures = support.retire_resources(docker, owner, containers, volumes, network, created)
        if image_created:
            failures.extend(support.retire_image(docker, owner, image, result.get('runner_image_id')))
        try:
            local.clean_snapshots(run)
        except (local.Invalid, OSError, subprocess.SubprocessError):
            failures.append('snapshot-cleanup')
        result['outer_cleanup'] = 'FAILED' if failures else 'PASSED'
        if failures:
            result['outer_cleanup_failures'] = sorted(set(failures))
        result.setdefault('export', {'status': 'NOT RUN'})
        (run / 'isolated-run.json').write_text(json.dumps(result, indent=2) + '\n')
        print('Evidence: ' + str(run))
    return support.final_exit_code(result)


if __name__ == '__main__':
    raise SystemExit(main())
