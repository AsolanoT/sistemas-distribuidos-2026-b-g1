# Synkro PostgreSQL and root infrastructure

CLI-05/VEN-20 main selection (2026-11-14): the seven affected DB/API/portal pins now follow their actual main merge commits; the other ten entries and the documentation revision are preserved. [Earlier QA selection and local-target evidence](docs/evidence/cli05-ven20-qa/selection.json) remains historical evidence of that installation, rather than a record of this selection's deployment. Both real API providers verified the generated consumer Pacts separately from OpenAPI conformance. This dependency update requires its own scoped root checks and does not establish a new full-platform acceptance.

Current status (2026-11-01): [current-root acceptance](docs/current-root-acceptance-2026-11-01.md) selects the reviewed Worker develop delivery and verifies real-Worker and controlled Sales acceptance. All 21 full-scope suites passed, including all seven Sales browser scenarios. Evidence export and both cleanup layers passed; independent team reproduction and promotions remain pending.

The [2026-10-31 composition alignment](docs/current-root-integration-2026-10-31.md) records Mongo `v2.0.1`, the exact Sales DB `v2.0.0` release commit and the reviewed Products Portal QA candidate. HU-INF-02 remains OPEN.

Earlier selections and execution records remain in the [2026-10-22 composition report](docs/composition-selection-2026-10-22.md); their original revisions and failures are preserved.

QA dependency update (2026-11-08): `synkro-sales-portal` is now pinned to the HU-VEN-19 QA selection `a4fb41c1e7482d4a7d73a022d6694561749b8606` (Sales PR #59, QA child `8ca6c055779dce38f0347b1051de88839d27670e`, same tree). Every other pin is unchanged, including `synkro-auth-portal` at `ff8308101ca8a4c4133498105506dac87ad314da` (HU-AUTH-17). This is a dependency-selection update only; it does not assert that any combined acceptance suite has been run against this pin.

The dependent main proposal selects Sales Portal `40713494a04eae1c5a5cc80b0df59c9d9465b2cd` and retains Auth Portal `8bb702e299b07a5b8dee2a7b2d99835c2588aa8b`. Every other main-proposal dependency is preserved. Application approvals and Ariel review remain required before integrating main; no main deployment is asserted.

Part of the **SynkroTech SAS Sales Management System** â€” organization `code-corhuila`.
Governance and documentation live in [`synkro-docs`](https://github.com/code-corhuila/synkro-docs).

## Branching

Three permanent branches. **None of them accepts a direct commit** â€” you enter through a child
branch and leave through a Pull Request.

```
develop  <--PR--  feat/... fix/... chore/...
qa       <--PR--  qa/...
main     <--PR--  release/...  hotfix/...
```

Promotion happens **by re-application** (`git cherry-pick -x`), never by merging one permanent
branch into another: `merge develop -> qa` and `merge qa -> main` do not exist in this model.

`main` requires **1 approval from `ariel5253`**. On `develop` and `qa` the team sets its own review
rule.

Full policy: `00-governance/branching-policy.md` in `synkro-docs`.

## Configuration and prerequisites

Use Linux containers, Docker Compose 2.24.4+ (include and test overrides), Python 3.11+, Node.js 22+ for the Mongo owner, and Bash for optional wrappers. Native Windows PowerShell is supported through Python. Local evidence used Docker Engine 29.3.1 and Compose 5.1.1. Install test dependencies with `python -m pip install -r requirements-test.txt`.

Repositories must be siblings. `dependencies.lock.json` records immutable published/candidate revisions used by CI; candidates need manual review/merge before approved pinning. `python scripts/fetch_dependencies.py` retrieves each absent sibling into a task-owned staging directory, verifies its exact HEAD and clean state, then publishes it. Interrupted retrieval removes only that staging directory so retry is possible. Dirty or different existing checkouts are refused. Failures identify the repository, Git operation and sanitized category, retain nonzero status and never publish raw Git diagnostics.

Both infrastructure repositories are private. Automatic CI now runs only root common-file, unit/Git, static and primary-protection checks. The separately dispatched `private-integration` workflow preserves all real cross-repository suites and explicitly fails if approved private read access is absent. The root GITHUB_TOKEN does not authorize private siblings; permissions are not broadened. The team can instead run the real suites using existing authorized local Git objects, without repository ownership or new Actions secrets. See [local validation and acceptance policy](docs/local-validation.md). Automatic green does not prove private integration or replace INF-PG-12.

Copy the selected `env/<environment>.env.example` to its ignored `.env` file. Every command selects `dev`, `qa` or `main` explicitly. Projects are `synkro-dev`, `synkro-qa`, `synkro-main`; operate them sequentially on shared `platform` DNS. Data volumes are `<project>_postgres-data`. Startup creates `platform` only if absent and refuses another environment's database aliases. Shutdown preserves volumes and the shared network.

Provide five distinct, nonempty PostgreSQL password files at absolute paths. Auth and bootstrap consume the same `AUTH_APP_PASSWORD_PATH`; trailing CR/LF handling matches Auth's reader. The administrator file must be UTF-8 with LF. Files require owner-only POSIX permissions (0600) or Windows ACLs limited to the current user, SYSTEM and local Administrators. Missing/publicly readable files fail before startup. Protect the Mongo environment file because the owner's CLI reads its secrets and creates protected `.runtime/<project>` files. Do not print expanded Compose configuration.

The PostgreSQL administrator differs from all application users. Flyway credentials and the Sales migration administrator URI are derived in memory. `SALES_APP_MONGODB_URI` is a separate complete URI using `sales_app`, `authSource=admin`, `replicaSet=rs0` and bounded timeouts. Administrator credentials must never be used there. The variable inventory documents the actual application consumers. The selected Worker revision is the reviewed develop delivery of the ADR-018 low-stock job (a candidate, not a tagged release); real-Worker acceptance is recorded in the current-root acceptance report.

On Linux, provision the external Grafana password file with mode 0600 and ownership readable by the shipped Grafana UID 472; the Compose bind mount preserves source ownership. The disposable observability fixture provisions only its newly created secret this way.

Keep real env files, PEMs, generated tokens, runtime secrets and backups out of Git. They are ignored. Supply secrets through protected files/input, avoiding process arguments and shell history. Sales mounts `JWT_PUBLIC_KEY_PATH` read-only as `/run/secrets/sales_jwt_public_key`; `compose.sales-api.override.yml` clears the inline `JWT_PUBLIC_KEY`, selects `JWT_PUBLIC_KEY_FILE` exclusively and sets `MONGODB_URI` from `SALES_APP_MONGODB_URI`, because Sales API `v2.0.0` reads `MONGODB_URI`, the name operations use for the runner's administrator URI. Products API `v2.0.0` verifies RS256 with its inline `JWT_PUBLIC_KEY`; full startup refuses a placeholder, a private key or a key different from `JWT_PUBLIC_KEY_PATH`. Sales consumes `MONGODB_TIMEOUT` (default `5s`) and `MONGODB_MAX_POOL_SIZE` (default `10`). Only Auth receives the private signing key.

## Preparation and complete startup

Compose profile/file controls are reserved to the operation. Environment files may set only `COMPOSE_PROJECT_NAME` among `COMPOSE_*` keys; inherited/default profile activation is disabled so ordinary startup cannot implicitly run migration tooling.

Default `full` mode includes both engines, all required runners, APIs, Workflow, Worker, Gateway, host, four portals and observability from their owners. Missing deliveries fail clearly; no service is silently omitted or substituted. The selected lock has historical complete-startup evidence; current full-HU acceptance remains pending as recorded in the current status report.

| Explicit preparation mode | Contents |
|---|---|
| `postgres` | PostgreSQL and instance bootstrap |
| `postgres-migrations` | PostgreSQL and real Auth/Products tooling runners |
| `mongo-migrations` | Published Mongo owner and secure Sales tooling runner |
| `observability` | Collector, Prometheus, Grafana |

Examples from this repository:

```sh
python scripts/synkro.py up dev --mode postgres-migrations
python scripts/synkro.py status dev --mode postgres-migrations
python scripts/synkro.py bootstrap dev --mode postgres-migrations
python scripts/synkro.py migrate dev --mode postgres-migrations --domain auth
python scripts/synkro.py migrate dev --mode postgres-migrations --domain products
python scripts/synkro.py down dev --mode postgres-migrations
python scripts/synkro.py up dev --mode mongo-migrations
python scripts/synkro.py migrate dev --mode mongo-migrations --domain sales
python scripts/synkro.py bootstrap dev --mode mongo-migrations --engine mongo
python scripts/synkro.py down dev --mode mongo-migrations
python scripts/synkro.py up dev --mode observability
python scripts/synkro.py status dev --mode observability
python scripts/synkro.py down dev --mode observability
```

Replace `dev` explicitly with `qa`/`main` when intended. `scripts/<operation>.sh` uses the same Python entrypoint; set `PYTHON` when Python is not named `python3`. Set `SYNKRO_NODE` to the Node executable if necessary. Arbitrary Docker flags are rejected; `down --volumes`, `down -v` and unknown environments fail everywhere. Tooling profiles stay stopped on ordinary startup. Readiness/subprocess waits are bounded and errors return nonzero with sensitive diagnostics suppressed.

`python scripts/synkro.py privileges dev --mode postgres-migrations` checks all four PostgreSQL domains after their owning migrations have been applied. Status verifies the selected engine, not business endpoint behavior. Once dependencies and full integration are ready, complete startup is `python scripts/synkro.py up dev`. Preparation never satisfies full-startup acceptance.

## PostgreSQL and migration ownership

Manual bootstrap first waits for the authenticated PostgreSQL server itself, then creates missing users and verifies full health. An incomplete login set may fail ordinary health while still allowing that explicit create-only operation; it must not block adding the missing user.

`synkro-db` uses `postgres:16.15-alpine3.23`, a scoped persistent volume, read-only bootstrap mounts, no host database port and bounded authenticated TCP health. Bootstrap creates only missing restricted `auth_app`, `customers_app`, `products_app`, `workflow_app` logins and their domain search paths. Existing passwords, memberships and configuration stay intact. SQL literal/identifier quoting treats credentials as data; transaction/advisory locking propagates errors without partially successful SQL bootstrap.

Domain schemas, tables, roles and grants belong to migrations. Bootstrap creates no ADMIN, business seed or extension. Auth/Products candidates set `environments.default.schemas` and `flyway.defaultSchema`, producing separate `auth_schema.flyway_schema_history` and `products_schema.flyway_schema_history`. Historical SQL is unchanged. Validation is enabled and no repair/checksum reset is used.

An existing `public.flyway_schema_history` stops migration. Obtain a backup and an owner-reviewed reconciliation procedure; no automatic history relocation/deletion is provided. Migration operations share an exclusive per-environment lock under `~/.synkro-operations`. Overlap fails; investigate stale locks manually after interruption rather than removing an active lock.

## Backup and disposable restoration

Real backups must be outside the whole sibling repository workspace, in operator-protected storage. PostgreSQL bundles contain globals with credential hashes/memberships, a custom database dump and completion metadata. Incomplete bundles never count as successful backups. PostgreSQL 16 restoration retains the original bootstrap-superuser identity and recorded grantors, omitting only its duplicate CREATE ROLE.

```sh
python scripts/synkro.py backup qa --mode postgres-migrations --destination /absolute/protected/backups
python scripts/synkro.py restore qa --backup /absolute/protected/backups/SELECT_COMPLETED_BUNDLE
python scripts/synkro.py backup qa --mode mongo-migrations --engine mongo --destination /absolute/protected/backups
```

Use absolute Windows paths in PowerShell. Every `qa`/`main` migration first obtains a successful backup of the affected engine. A failed backup prevents the runner from starting.

PostgreSQL restore automatically creates an exclusively labeled new disposable target, verifies restoration, then verifies ownership/mounts before removing its container and volume. It never overwrites an existing environment. Mongo operations delegate to `synkro-infra-mongo/scripts/mongo.mjs`; bootstrap remains owned there. Mongo archives exclude identities/grants. Published Sales recovery first bootstraps a fresh independent target and applies all ten changesets with the real Sales runner, establishing its own users, roles, grants, schema and history. The owner then imports only `sales.sale` documents, retaining the target's authentication, indexes, validator and independently created history. Importing source history or relying on its no-op update is not the recovery procedure.

Mongo restore requires an already prepared empty disposable target from the owner's recorded lifecycle:

```sh
python scripts/synkro.py restore qa --engine mongo --backup /absolute/protected/backups/SELECT_COMPLETED_MONGO_BUNDLE --target-env-file /absolute/protected/disposable-restore.env --manifest /absolute/protected/disposable-manifest.json
```

Prepare the target through the owner's disposable lifecycle and supported runner; retain its recorded runner image and manifest. Root dispatches `restore-sales-disposable` with that manifest and the selected Sales checkout. The owner checks exact project/test-run/container/network/volume identities, the ten-change baseline and empty `sale`; persistent targets are refused. Use its manifest-based cleanup guard, never shared-network deletion or broad pruning. Real authorization recovery must check allowed read/insert/update and denied deletion/cross-database access as the target's `sales_app`.

## Identity and observability

`python scripts/synkro.py dev-identity dev` exclusively creates ignored owner-protected RSA keys and fixed SERVICE tokens for Workflow/Worker. It refuses existing outputs and `qa`/`main` before reading configuration. SERVICE claims do not create human ADMIN users. Real signing belongs to Auth; only Auth mounts its private key. All examples use `VITE_DEV_SIGN_IN=false`; non-dev settings other than false fail.

Initial ADMIN sequence: start PostgreSQL, complete Auth migrations, verify domain privileges and append-only audit, keep normal traffic closed, then run the packaged Auth CLI from published PR #10 with protected operator input and correlation identity. Follow the owning README's service-image invocation: replace the HTTP entrypoint with `java`, select `co.edu.corhuila.synkro.auth.app.InitialAdminCli` through Spring's `PropertiesLauncher`, connect as `auth_app` with `SPRING_DATASOURCE_PASSWORD_FILE`, and provide `--password-file`, `SYNKRO_INIT_OPERATOR` and `--correlation-id`. Mount both inputs read-only and readable by the image's non-root `synkro` user. Remove temporary initialization material after execution. The first invocation creates ADMIN and its OPERATOR audit atomically; the second returns `already_initialized` with no additional rows. Infrastructure implements no alternative initializer, SQL seed or default password. `tests/auth_initialization.py` verifies the shipped CLI and existing guarded Auth suite exclusively in a disposable database.

Collector `0.123.0`, Prometheus `3.2.1` and Grafana `11.6.0` are explicit versions. Grafana reads a password file. Prometheus/Grafana publish only loopback 9090/3000; OTLP stays internal. Tests validated configuration, healthy startup, Collector health and Grafana/Prometheus connectivity. Service instrumentation and end-to-end traces are not established.

## Verification commands

From a reviewed dependency snapshot:

```sh
python -m unittest discover -s tests -p 'test_*.py'
python scripts/verify_protected.py
python tests/integration.py
python tests/db_regressions.py auth
python tests/db_regressions.py products
node tests/mongo_sales.mjs
# From ../synkro-infra-mongo, run owner suites using the selected Sales sibling:
# node tests/configuration.test.mjs
# node tests/integration.mjs
# node tests/sales-integration.mjs --sales-checkout ../synkro-sales-db
python tests/auth_initialization.py
python tests/sales_runtime.py
python tests/observability.py
python tests/portal_delivery.py
python tests/dependencies.py
```

The prerequisite command now succeeds for the approved locked owner deliveries. Explicit private integration runs these checks unchanged; automatic CI is root-only. The local verifier runs all applicable delivered checks and reports full prerequisites independently, without converting failures or skipped checks into passes. Actual complete-root startup evidence is recorded separately; subset jobs alone do not certify it. Destructive regression/rollback tests use only exclusive labeled disposable resources. Cleanup checks execution, project, mounts and volumes before deletion. Existing data and shared `platform` are preserved. This task creates no PR, PR merge, issue closure or promotion; published develop was merged only into the authorized Sales working branch.

## Reproducible local integration

```sh
python scripts/verify_local.py --source-workspace /absolute/sibling/workspace --scope available
python scripts/verify_local.py --source-workspace /absolute/sibling/workspace --scope full
```

`--suite NAME` (repeatable, only with `--scope available`) runs a named subset that can never exit 0. `python scripts/verify_lock_tags.py` checks that every delivered lock entry peels from its recorded annotated tag object. On a shared Docker daemon other work can change resources during a run, and the audit then refuses to certify cleanup; `python tests/isolated/run.py --source-workspace <workspace> --root-revision <sha> --scope full` runs the same verifier on an exclusive disposable `docker:dind` daemon and removes only what it labelled.

Use the workspace containing all synkro-* repositories, not one repository. Keep their current branches and user changes: independent temporary snapshots use the exact committed root/lock SHAs. Default storage is a unique protected run directory under the system temporary directory; `--output-parent` must be outside the source workspace. No desktop path is hardcoded. Missing local objects block only dependent suites; `--allow-fetch` explicitly permits retrieval into the isolated copy using existing approved access. No Actions secret is needed or inherited by integration children.

Exit 1 means test/execution/cleanup failure, exit 2 means incomplete full acceptance (including successful available subsets), exit 130 means handled interruption. Exit 0 is reserved for actual full-platform acceptance, never synthesized from successful subsets or file presence. All mandatory owners are delivered in the current approved lock. Full scope includes complete-root and real Customers browser suites; their actual exits and cleanup determine success. See the contract for tools, deadlines, evidence, cleanup safeguards and the policy review needed before local evidence can replace a remote-CI requirement.

## HU-VEN-12 real browser acceptance

The `sales-registration-browser` suite drives a real browser through the host and Gateway to the real Workflow, Customers, Products, Sales and Auth inside the existing disposable full-root fixture. It is **implemented and statically verified, not executed**; it reports BLOCKED when the pinned Sales Portal predates HU-VEN-12 and never changes the official lock. See [method, candidate-revision run, resources and approvals](docs/sales-registration-browser-acceptance.md). Run only named suites with `scripts/verify_local.py ... --suite NAME`.

## Consolidated final technical review

See [current evidence, reused SHA provenance and formal acceptance gates](docs/final-technical-review.md). Cut 1–9 normal merges are reconciled; the remaining original PR contains verification/CI/documentation and final integration only. Private workflow_dispatch runs the exact full owned plan, preserving its45-minute deadline. Automatic green CI is root-only evidence, not private acceptance. Optional test-only Sales runner cache and independent reproduction safeguards are documented in the final package checklist.
