"""Closed supplementary selections, separate from the normal full-suite plan."""
from pathlib import Path
import sys

CHOICES = ('sales-persistence', 'review-main', 'review-develop')
REVIEW_PORTS = {'review-main': (17773, 18080), 'review-develop': (17774, 18081)}


def validate(name, scope, suites):
    if name is None:
        return
    if name not in CHOICES:
        raise ValueError('Unknown supplementary selection')
    if scope != 'available' or suites:
        raise ValueError('--supplement requires --scope available and cannot combine with --suite')


def published_ports(name):
    validate(name, 'available', None)
    if name not in REVIEW_PORTS:
        return []
    front, gateway = REVIEW_PORTS[name]
    return ['-p', f'127.0.0.1:{front}:5173', '-p', f'127.0.0.1:{gateway}:8000']


def plan(name, layout, owners):
    validate(name, 'available', None)
    root = Path(layout) / 'synkro-infra-postgres'
    if name == 'sales-persistence':
        command = [sys.executable, str(root / 'tests/inf06_sales_persistence.py')]
        suite, timeout = 'inf06-sales-persistence', 9000
    elif name in REVIEW_PORTS:
        command = [sys.executable, str(root / 'tests/inf06_review.py'), '--origin',
                   f'http://127.0.0.1:{REVIEW_PORTS[name][0]}', '--max-wait-seconds', '21600']
        suite, timeout = 'inf06-review', 22500
    else:
        raise ValueError('Supplementary selection is required')
    return {'name': suite, 'command': command, 'cwd': root,
            'requires': ['docker', 'python-test-dependencies', *owners], 'timeout': timeout}
