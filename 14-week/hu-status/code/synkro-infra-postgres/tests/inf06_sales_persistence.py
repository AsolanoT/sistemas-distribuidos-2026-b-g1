"""HU-INF-06 supplementary verifier: a persisted sale survives an owned Sales API restart.

It adds no orchestration of its own: tests/full_composition.py creates and cleans the owned project,
network, secrets and services; this module only supplies the extension that runs once every service is
healthy and before the fixture is torn down (the same mechanism tests/worker_real_acceptance.py and
tests/sales_registration_browser.py already use). Registration happens only through the public saga
endpoint (Gateway -> Workflow); this module never POSTs to Sales directly and never touches SQL or a
Mongo driver. It also issues one public `PUT /api/v1/products/{id}` as ADMIN, to prove a later public
price change never changes an already-registered sale's frozen total. The only mutation of a running
container is `context.services.restart('synkro-sales-api')`, already allowlisted by
tests/service_control.OwnedServices.
"""
import hashlib
import json
from pathlib import Path
import sys
import time
import uuid

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tests'))
sys.path.insert(0, str(ROOT / 'scripts'))
import full_composition
from full_composition import owner_guard
import operations as ops  # noqa: E402
import sales_browser_support as support  # noqa: E402
import verify_local as local  # noqa: E402
from worker_real_acceptance import HttpApi  # noqa: E402

RESULT_ROOT = 'inf06-sales-persistence-root-result.json'
RESULT = 'inf06-sales-persistence-result.json'
SERVICE = 'synkro-sales-api'
# No special runtime is needed: registration goes through the real saga at its normal pace.
FIXTURE_OPTIONS = {}
SAGA_DEADLINE_SECONDS = 90
RESTART_DEADLINE_SECONDS = 90
PRICE_CENTS = 4321
UPDATED_PRICE_CENTS = PRICE_CENTS + 1500


class ProtocolError(Exception):
    """Carries only a fixed category; never a body, a token or a raw exception message."""
    def __init__(self, category):
        super().__init__(category)
        self.category = category


def run_scenario(api, services, admin, *, clock, sleep, tag):
    """Real registration through the public saga endpoint, persistence across an owned Sales restart,
    a frozen total against a later public price change, the authorization matrix and idempotent
    replay. Returns only fixed categories/booleans/counts."""
    checks = []

    def expect(status, accepted, category):
        if status not in accepted:
            raise ProtocolError(category)

    def login(email, password):
        code, body = api.call('POST', '/api/v1/auth/login', body={'email': email, 'password': password})
        expect(code, (200,), 'fixture-login')
        return body['accessToken']

    def register_person(email, role, bearer):
        code, body = api.call('POST', '/api/v1/auth/register', token=bearer, key=uuid.uuid4().hex,
                              body={'name': 'INF-06 persistence ' + tag, 'email': email,
                                    'password': secret, 'role': role})
        expect(code, (201,), 'fixture-setup')
        return body

    admin_token = login(admin['email'], admin['password'])
    secret = uuid.uuid4().hex + uuid.uuid4().hex
    owner_email, other_email, inventory_email = (
        'inf06-owner-%s@example.test' % tag, 'inf06-other-%s@example.test' % tag, 'inf06-inventory-%s@example.test' % tag)
    for email, role in ((owner_email, 'SALESPERSON'), (other_email, 'SALESPERSON'), (inventory_email, 'INVENTORY')):
        register_person(email, role, admin_token)
    owner_token, other_token, inventory_token = (login(owner_email, secret), login(other_email, secret), login(inventory_email, secret))
    checks.append('fixture-identities-created-through-public-register-and-login')

    code, category = api.call('POST', '/api/v1/products/categories', token=admin_token, key=uuid.uuid4().hex,
                              body={'name': 'INF-06 ' + tag})
    expect(code, (201,), 'fixture-setup')
    category_id = category['categoryId']
    product_name = 'INF-06 product ' + tag
    code, product = api.call('POST', '/api/v1/products', token=admin_token, key=uuid.uuid4().hex,
                             body={'name': product_name, 'priceCents': PRICE_CENTS, 'categoryId': category_id})
    expect(code, (201,), 'fixture-setup')
    product_id = product['productId']
    code, _ = api.call('POST', '/api/v1/products/%s/stock-adjustments' % product_id, token=admin_token,
                       key=uuid.uuid4().hex, body={'delta': 10, 'reason': 'INF-06 persistence fixture'})
    expect(code, (200, 201), 'fixture-setup')
    code, customer = api.call('POST', '/api/v1/customers', token=admin_token, key=uuid.uuid4().hex,
                              body={'name': 'INF-06 customer ' + tag, 'identityDocument': ('INF06' + tag)[:30]})
    expect(code, (201,), 'fixture-setup')
    customer_id = customer['customerId']

    def stock():
        code, body = api.call('GET', '/api/v1/products/' + product_id, token=admin_token)
        expect(code, (200,), 'product-unavailable')
        return body['stock']

    def detail(bearer):
        return api.call('GET', '/api/v1/sales/' + sale_id, token=bearer)

    def history(bearer):
        code, body = api.call('GET', '/api/v1/sales?customerId=' + customer_id, token=bearer)
        expect(code, (200,), 'sale-history-unavailable')
        return body

    def terminal_saga(saga_id, bearer):
        deadline = clock() + SAGA_DEADLINE_SECONDS
        while True:
            code, body = api.call('GET', '/api/v1/sagas/' + saga_id, token=bearer)
            expect(code, (200,), 'saga-unavailable')
            if body['status'] != 'RUNNING':
                return body
            if clock() >= deadline:
                raise ProtocolError('saga-deadline-exceeded')
            sleep(1)

    baseline_stock = stock()
    checks.append('fixture-created-through-public-apis')

    quantity = 2
    saga_body = {'customerId': customer_id, 'lines': [{'productId': product_id, 'quantity': quantity}]}
    idempotency_key = uuid.uuid4().hex
    code, saga = api.call('POST', '/api/v1/sagas/register-sale', token=owner_token, key=idempotency_key, body=saga_body)
    expect(code, (200, 201), 'registration-rejected')
    terminal = terminal_saga(saga['sagaId'], owner_token)
    if terminal['status'] != 'COMPLETED':
        raise ProtocolError('registration-not-completed')
    sale_id = terminal['saleId']
    checks.append('registered-through-the-public-saga-endpoint')

    code, before_detail = detail(admin_token)
    expect(code, (200,), 'sale-detail-unavailable')
    before_history = history(admin_token)
    before_stock = stock()
    expected_total = quantity * PRICE_CENTS
    if before_stock != baseline_stock - quantity:
        raise ProtocolError('stock-not-decremented-once')
    if before_history['meta']['total'] != 1:
        raise ProtocolError('sale-history-count-mismatch')
    if sale_id not in {item['saleId'] for item in before_history['data']}:
        raise ProtocolError('sale-missing-from-history')
    if before_detail['totalCents'] != expected_total or before_detail['customerId'] != customer_id:
        raise ProtocolError('sale-amount-mismatch')
    checks.append('sale-persisted-with-frozen-total-and-single-stock-deduction')

    code, _ = api.call('PUT', '/api/v1/products/' + product_id, token=admin_token,
                       body={'name': product_name, 'priceCents': UPDATED_PRICE_CENTS, 'categoryId': category_id})
    expect(code, (200,), 'price-change-rejected')
    code, after_price_change_detail = detail(admin_token)
    expect(code, (200,), 'sale-detail-unavailable')
    if after_price_change_detail['totalCents'] != expected_total:
        raise ProtocolError('frozen-total-changed-after-price-update')
    checks.append('frozen-total-unaffected-by-later-public-price-change')

    before_container = services.describe(SERVICE)
    services.restart(SERVICE)
    after_container = services.describe(SERVICE)
    if before_container['image'] != after_container['image'] or before_container['started_at'] == after_container['started_at']:
        raise ProtocolError('restart-not-observed')

    def wait_sales_back():
        deadline = clock() + RESTART_DEADLINE_SECONDS
        while True:
            code, body = detail(admin_token)
            if code == 200:
                return body
            if clock() >= deadline:
                raise ProtocolError('sales-restart-deadline-exceeded')
            sleep(1)

    after_detail = wait_sales_back()
    after_history = history(admin_token)
    after_stock = stock()
    if after_detail != before_detail:
        raise ProtocolError('sale-detail-changed-after-restart')
    if after_history['meta']['total'] != before_history['meta']['total']:
        raise ProtocolError('sale-history-changed-after-restart')
    if sale_id not in {item['saleId'] for item in after_history['data']}:
        raise ProtocolError('sale-missing-from-history-after-restart')
    if after_stock != before_stock:
        raise ProtocolError('stock-changed-after-restart')
    checks.append('sale-history-and-detail-survive-owned-sales-api-restart')

    code, _ = detail(admin_token); expect(code, (200,), 'admin-denied')
    code, _ = detail(owner_token); expect(code, (200,), 'owner-denied')
    code, _ = detail(other_token); expect(code, (403,), 'other-salesperson-not-denied')
    code, _ = detail(inventory_token); expect(code, (403,), 'inventory-not-denied')
    code, _ = api.call('POST', '/api/v1/sagas/register-sale', token=inventory_token, key=uuid.uuid4().hex, body=saga_body)
    expect(code, (403,), 'inventory-registration-not-denied')
    code, _ = api.call('GET', '/api/v1/sales/' + sale_id)
    expect(code, (401,), 'missing-credential-not-401')
    code, _ = api.call('GET', '/api/v1/sales/' + sale_id, token='not-a-valid-credential')
    expect(code, (401,), 'invalid-credential-not-401')
    code, _ = api.call('GET', '/api/v1/sales/' + str(uuid.uuid4()), token=admin_token)
    expect(code, (404,), 'unknown-sale-not-404')
    checks.append('authorization-matrix-admin-owner-other-inventory-401-404')

    code, replay = api.call('POST', '/api/v1/sagas/register-sale', token=owner_token, key=idempotency_key, body=saga_body)
    expect(code, (200,), 'replay-rejected')
    if replay.get('sagaId') != saga['sagaId']:
        raise ProtocolError('replay-saga-mismatch')
    replay_terminal = terminal_saga(replay['sagaId'], owner_token)
    if replay_terminal.get('saleId') != sale_id:
        raise ProtocolError('replay-sale-mismatch')
    if history(admin_token)['meta']['total'] != 1:
        raise ProtocolError('replay-created-duplicate-sale')
    if stock() != after_stock:
        raise ProtocolError('replay-deducted-stock-again')
    checks.append('idempotent-replay-no-duplicate-sale-or-stock')

    return {'status': 'PASSED',
            'method': 'Real API via Gateway/Workflow of the owned fixture; registration only through POST /api/v1/sagas/register-sale',
            'checks': checks, 'sale_total_cents': expected_total, 'stock_deductions_observed': 1,
            'sales_api_restart': {'before': before_container, 'after': after_container}}


def callback(context):
    """After-healthy extension of the full-root fixture; a violated protocol fails the fixture with a category."""
    try:
        summary = run_scenario(HttpApi(), context.services, {'email': context.admin_email, 'password': context.admin_password},
                               clock=time.monotonic, sleep=time.sleep, tag=uuid.uuid4().hex[:8])
    except ProtocolError as error:
        raise ops.Failure('inf06 sales persistence failed: ' + error.category) from None
    except (KeyError, TypeError, ValueError, IndexError):
        raise ops.Failure('inf06 sales persistence failed: unexpected-response') from None
    return {'inf06_sales_persistence': summary}


def read_extension(run):
    try:
        root_result = json.loads((run / RESULT_ROOT).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {}, 'NOT RUN'
    return (root_result.get('extension') or {}).get('inf06_sales_persistence', {}), root_result.get('cleanup', 'NOT RUN')


def execute():
    run = owner_guard(ROOT)
    root_sha = local.git(ROOT, 'rev-parse', 'HEAD')
    lock_bytes = local.committed_lock(ROOT, root_sha)  # committed bytes, never a rewritten lock
    pins = {entry['name']: entry['revision'] for entry in local.validate_lock(json.loads(lock_bytes))}
    for name, revision in pins.items():
        local.verify_snapshot(ROOT.parent / name, revision)
    failure = None
    try:
        full_composition.execute(after_healthy=callback, result_name=RESULT_ROOT, fixture_options=FIXTURE_OPTIONS)
    except ops.Failure as error:
        failure = error
    summary, cleanup = read_extension(run)
    status = summary.get('status', 'FAILED') if summary else 'FAILED'
    evidence = {
        'format': 1, 'suite': 'inf06-sales-persistence', 'status': status,
        'root_sha': root_sha, 'lock_sha256': hashlib.sha256(lock_bytes).hexdigest(),
        'dependencies': dict(sorted(pins.items())), 'result': summary, 'cleanup': cleanup,
        'method': 'Real API via Gateway/Workflow of the owned fixture; registration only through POST /api/v1/sagas/register-sale, never a direct Sales POST or SQL',
    }
    support.write_evidence(run / RESULT, support.sanitize(evidence))
    if status != 'PASSED' or failure is not None or cleanup != 'PASSED':
        raise failure or ops.Failure('inf06 sales persistence: fixture did not produce a passing, cleanly-cleaned result')
    return status


if __name__ == '__main__':
    try:
        outcome = execute()
    except ops.Failure as error:
        print('FAIL inf06 sales persistence: ' + str(error), file=sys.stderr)
        raise SystemExit(1)
    print('INF-06 sales persistence: ' + outcome)
    raise SystemExit(0)
