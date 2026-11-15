"""Protocol of the HU-INF-06 supplementary sales-persistence verifier.

The simulated world below is a test double for Auth/Products/Customers/Workflow/Sales behind the
Gateway. It only exercises the acceptance protocol's sequencing and its failure detection; the real
persistence across a restart is what Codex's isolated Docker execution observes against the real
MongoDB-backed Sales API.
"""
import json
import ast
from pathlib import Path
import sys
import unittest
import uuid

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tests'))
sys.path.insert(0, str(ROOT / 'scripts'))
import inf06_sales_persistence as acceptance  # noqa: E402
import operations as ops  # noqa: E402

PRICE_CENTS = 4321
SENTINEL = 'SENTINEL-CREDENTIAL-7f3'


class World:
    """Auth + Products + Customers + Workflow + Sales double behind the Gateway, on a simulated clock.

    `bugs` injects specific protocol violations so the tests prove the acceptance actually catches them;
    without a bug, every scenario behaves like the real public contract.
    """
    def __init__(self, bugs=()):
        self.now, self.bugs = 0.0, set(bugs)
        self.stock, self.sales, self.sagas, self.keys, self.customers_count = {}, {}, {}, {}, {}
        self.users = {'a@example.test': {'password': 'unused', 'role': 'ADMIN'}}
        self.tokens = {'admin-credential': 'a@example.test'}
        self.restarts, self.owned = 0, True
        self.image, self.image_id, self.started_at = 'proj-synkro-sales-api', 'sha256:' + 'ab' * 32, 'start-0'
        self.history_phantom = None

    def clock(self):
        return self.now

    def sleep(self, seconds):
        self.now += seconds

    def restart(self, service):
        assert service == 'synkro-sales-api'
        if not self.owned:
            raise ops.Failure('not owned')
        self.restarts += 1
        self.started_at = 'start-%d' % self.restarts
        if 'lose-sale-on-restart' in self.bugs:
            self.sales.clear()
            self.customers_count.clear()
        if 'history-swaps-sale-on-restart' in self.bugs:
            self.history_phantom = str(uuid.uuid4())

    def describe(self, service):
        return {'service': service, 'container': 'abcdef012345', 'image': self.image,
                'image_id': self.image_id, 'started_at': self.started_at}

    def _user_for(self, token):
        return self.users.get(self.tokens.get(token)) if token else None

    def call(self, method, path, token=None, body=None, key=None):
        path, _, query = path.partition('?')
        user = self._user_for(token)
        if path == '/api/v1/auth/login':
            account = self.users.get(body['email'])
            if not account or account['password'] != body['password']:
                return 401, None
            issued = next((t for t, e in self.tokens.items() if e == body['email']), None) or ('token:' + body['email'])
            self.tokens[issued] = body['email']
            return 200, {'accessToken': issued}
        if path == '/api/v1/auth/register':
            if not user or user['role'] != 'ADMIN':
                return 403, None
            self.users[body['email']] = {'password': body['password'], 'role': body['role']}
            return 201, {'userId': str(uuid.uuid4()), 'email': body['email']}
        if not token or token == 'not-a-valid-credential' or user is None:
            return 401, None
        if path == '/api/v1/products/categories' and method == 'POST':
            return 201, {'categoryId': str(uuid.uuid4())}
        if path == '/api/v1/products' and method == 'POST':
            product = str(uuid.uuid4())
            self.stock[product] = 0
            return 201, {'productId': product}
        if path.endswith('/stock-adjustments'):
            self.stock[path.split('/')[4]] += body['delta']
            return 201, {}
        if path.startswith('/api/v1/products/') and method == 'GET':
            return 200, {'stock': self.stock[path.rsplit('/', 1)[1]]}
        if path.startswith('/api/v1/products/') and method == 'PUT':
            if user['role'] != 'ADMIN':
                return 403, None
            if 'price-change-leaks-into-past-sale' in self.bugs:
                for sale in self.sales.values():
                    sale['totalCents'] = body['priceCents'] * 2
            return 200, {'productId': path.rsplit('/', 1)[1], 'name': body['name'],
                         'priceCents': body['priceCents'], 'categoryId': body['categoryId']}
        if path == '/api/v1/customers' and method == 'POST':
            customer = str(uuid.uuid4())
            self.customers_count[customer] = 0
            return 201, {'customerId': customer}
        if path == '/api/v1/sagas/register-sale' and method == 'POST':
            if user['role'] != 'SALESPERSON':
                return 403, None
            if key in self.keys:
                saga_id = self.keys[key]
                if 'double-deduct-replay' in self.bugs:
                    for line in body['lines']:
                        self.stock[line['productId']] -= line['quantity']
                if 'duplicate-sale-on-replay' in self.bugs:
                    sale_id = str(uuid.uuid4())
                    total = sum(line['quantity'] * PRICE_CENTS for line in body['lines'])
                    self.sales[sale_id] = {'customerId': body['customerId'], 'totalCents': total, 'createdBy': self.tokens[token]}
                    self.customers_count[body['customerId']] = self.customers_count.get(body['customerId'], 0) + 1
                return 200, {'sagaId': saga_id}
            for line in body['lines']:
                if self.stock.get(line['productId'], 0) < line['quantity']:
                    return 422, None
            for line in body['lines']:
                self.stock[line['productId']] -= line['quantity']
            saga_id, sale_id = str(uuid.uuid4()), str(uuid.uuid4())
            total = sum(line['quantity'] * PRICE_CENTS for line in body['lines'])
            self.sales[sale_id] = {'customerId': body['customerId'], 'totalCents': total, 'createdBy': self.tokens[token]}
            self.customers_count[body['customerId']] = self.customers_count.get(body['customerId'], 0) + 1
            self.sagas[saga_id] = {'status': 'RUNNING' if 'never-completes' in self.bugs else 'COMPLETED', 'saleId': sale_id}
            self.keys[key] = saga_id
            return 201, {'sagaId': saga_id}
        if path.startswith('/api/v1/sagas/') and method == 'GET':
            saga = self.sagas[path.rsplit('/', 1)[1]]
            return 200, {'status': saga['status'], 'saleId': saga.get('saleId'), 'sagaId': path.rsplit('/', 1)[1]}
        if path.startswith('/api/v1/sales/') and method == 'GET':
            sale = self.sales.get(path.rsplit('/', 1)[1])
            if sale is None:
                return 404, None
            if user['role'] == 'INVENTORY':
                return 403, None
            if (user['role'] == 'SALESPERSON' and 'leaky-authorization' not in self.bugs
                    and self.tokens[token] != sale['createdBy']):
                return 403, None
            return 200, dict(sale)
        if path == '/api/v1/sales' and method == 'GET':
            customer_id = dict(part.split('=') for part in query.split('&')).get('customerId')
            count = self.customers_count.get(customer_id, 0)
            if self.history_phantom and count:
                data = [{'saleId': self.history_phantom, 'customerId': customer_id}]
            else:
                data = [{'saleId': sale_id, 'customerId': sale['customerId']}
                        for sale_id, sale in self.sales.items() if sale['customerId'] == customer_id]
            return 200, {'data': data, 'meta': {'total': count}}
        raise AssertionError('unexpected request ' + method + ' ' + path)


class FakeServices:
    def __init__(self, world):
        self.world = world

    def restart(self, service):
        self.world.restart(service)

    def describe(self, service):
        return self.world.describe(service)


def run(world, **kwargs):
    arguments = dict(clock=world.clock, sleep=world.sleep, tag='abc123')
    arguments.update(kwargs)
    return acceptance.run_scenario(world, FakeServices(world), {'email': 'a@example.test', 'password': 'unused'}, **arguments)


class ScenarioTest(unittest.TestCase):
    def test_full_lifecycle_persists_through_an_owned_sales_restart(self):
        world = World()
        summary = run(world)
        self.assertEqual(summary['status'], 'PASSED')
        self.assertEqual(world.restarts, 1)
        self.assertEqual(summary['sale_total_cents'], 2 * PRICE_CENTS)
        self.assertEqual(summary['stock_deductions_observed'], 1)
        self.assertEqual(summary['sales_api_restart']['before']['image'], summary['sales_api_restart']['after']['image'])
        self.assertNotEqual(summary['sales_api_restart']['before']['started_at'], summary['sales_api_restart']['after']['started_at'])
        self.assertIn('sale-history-and-detail-survive-owned-sales-api-restart', summary['checks'])
        self.assertIn('frozen-total-unaffected-by-later-public-price-change', summary['checks'])
        self.assertIn('idempotent-replay-no-duplicate-sale-or-stock', summary['checks'])
        self.assertIn('authorization-matrix-admin-owner-other-inventory-401-404', summary['checks'])

    def test_only_the_owned_sales_api_is_ever_restarted(self):
        world = World()
        run(world)
        self.assertEqual(world.restarts, 1)
        with self.assertRaises(AssertionError):
            world.restart('synkro-worker')

    def test_restart_of_a_service_the_execution_does_not_own_is_not_swallowed(self):
        world = World()
        world.owned = False
        with self.assertRaises(ops.Failure):
            run(world)

    def test_lost_persistence_after_restart_is_a_protocol_failure_not_a_silent_pass(self):
        with self.assertRaises(acceptance.ProtocolError) as caught:
            run(World(bugs={'lose-sale-on-restart'}))
        self.assertEqual(caught.exception.category, 'sales-restart-deadline-exceeded')

    def test_a_replay_that_deducts_stock_again_is_refused(self):
        with self.assertRaises(acceptance.ProtocolError) as caught:
            run(World(bugs={'double-deduct-replay'}))
        self.assertEqual(caught.exception.category, 'replay-deducted-stock-again')

    def test_a_replay_that_creates_a_duplicate_sale_is_refused(self):
        with self.assertRaises(acceptance.ProtocolError) as caught:
            run(World(bugs={'duplicate-sale-on-replay'}))
        self.assertEqual(caught.exception.category, 'replay-created-duplicate-sale')

    def test_another_salespersons_access_leaking_through_is_refused(self):
        with self.assertRaises(acceptance.ProtocolError) as caught:
            run(World(bugs={'leaky-authorization'}))
        self.assertEqual(caught.exception.category, 'other-salesperson-not-denied')

    def test_a_history_list_that_swaps_the_concrete_sale_but_keeps_the_same_count_is_refused(self):
        with self.assertRaises(acceptance.ProtocolError) as caught:
            run(World(bugs={'history-swaps-sale-on-restart'}))
        self.assertEqual(caught.exception.category, 'sale-missing-from-history-after-restart')

    def test_a_public_price_change_that_leaks_into_a_past_sale_total_is_refused(self):
        with self.assertRaises(acceptance.ProtocolError) as caught:
            run(World(bugs={'price-change-leaks-into-past-sale'}))
        self.assertEqual(caught.exception.category, 'frozen-total-changed-after-price-update')

    def test_a_saga_that_never_completes_fails_at_a_deadline_instead_of_hanging(self):
        world = World(bugs={'never-completes'})
        with self.assertRaises(acceptance.ProtocolError) as caught:
            run(world)
        self.assertEqual(caught.exception.category, 'saga-deadline-exceeded')
        self.assertLess(world.now, 200)

    def test_summary_is_public_only(self):
        text = json.dumps(run(World()))
        for forbidden in ('admin-credential', 'password', 'a@example.test', 'token:'):
            self.assertNotIn(forbidden, text)


class WiringTest(unittest.TestCase):
    def source(self, path):
        return (ROOT / path).read_text(encoding='utf-8')

    def test_registration_only_ever_uses_the_public_saga_endpoint(self):
        text = self.source('tests/inf06_sales_persistence.py')
        self.assertIn('/api/v1/sagas/register-sale', text)
        for banned in ("'POST', '/api/v1/sales'", 'INSERT INTO', '.sql(', 'env.sql', 'docker run',
                       'mongo', 'pymongo', 'jwt.encode', 'private_key'):
            self.assertNotIn(banned, text)

    def test_restart_targets_only_the_allowlisted_sales_service(self):
        text = self.source('tests/inf06_sales_persistence.py')
        calls = [node for node in ast.walk(ast.parse(text)) if isinstance(node, ast.Call)
                 and isinstance(node.func, ast.Attribute) and node.func.attr == 'restart']
        self.assertEqual(len(calls), 1)
        self.assertEqual(ast.unparse(calls[0]), 'services.restart(SERVICE)')
        control = self.source('tests/service_control.py')
        self.assertIn("'synkro-sales-api'", control)

    def test_callback_failure_is_a_fixture_failure_with_only_a_category(self):
        class Context:
            admin_email, admin_password, services = 'a@example.test', 'unused', None
        original = acceptance.run_scenario

        def boom(*args, **kwargs):
            raise acceptance.ProtocolError('sales-restart-deadline-exceeded')
        acceptance.run_scenario = boom
        try:
            with self.assertRaises(ops.Failure) as caught:
                acceptance.callback(Context())
        finally:
            acceptance.run_scenario = original
        self.assertIn('sales-restart-deadline-exceeded', str(caught.exception))

    def test_fixture_options_are_explicit_and_add_no_special_runtime(self):
        self.assertEqual(acceptance.FIXTURE_OPTIONS, {})

    def test_module_is_independent_of_the_canonical_full_composition_entrypoint(self):
        # Keeps the two frozen-selection canonical full21 runs attributable to the existing code only.
        self.assertNotIn('inf06_sales_persistence', self.source('tests/full_composition.py'))
        self.assertNotIn('inf06_sales_persistence', self.source('scripts/operations.py'))

    def test_entry_reuses_the_existing_full_root_fixture_and_owner_guard(self):
        text = self.source('tests/inf06_sales_persistence.py')
        self.assertIn('full_composition.execute(after_healthy=', text)
        self.assertIn('owner_guard(', text)
        self.assertNotIn('docker compose', text)

    def test_evidence_is_sanitized_before_publication(self):
        self.assertIn('support.sanitize(evidence)', self.source('tests/inf06_sales_persistence.py'))


if __name__ == '__main__':
    unittest.main()
