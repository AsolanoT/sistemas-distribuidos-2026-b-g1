# Technical Backlog

> Technical debt and deferred improvements are listed separately from unresolved
> delivery defects and decision gaps. Deferred improvements record the accepted
> cost and trigger; an open discrepancy names its owner and required closing
> evidence. Listing a defect here does not accept it, defer required MVP behavior,
> create a new HU or establish that the affected implementation is correct.

---

## Active items

### TD-001 — Daily sales closing job in the worker

| Field | Value |
|-------|-------|
| **ID** | TD-001 |
| **Description** | Add a second scheduled job to `synkro-worker` that produces a frozen daily snapshot of sales totals. Currently, reports aggregate the `sale` collection live (ADR-002, ADR-010 Decision 4); a closing would write a daily summary document that reports can read instead of re-aggregating |
| **Reference** | ADR-007 Decision 6, Option C (evaluated and deferred) |
| **Impact if not resolved** | Reports always query live data, which is acceptable at current volume but may become slow as sales grow |
| **Trigger to pick up** | PO decision, or report response time exceeds the 5-second statement timeout (`cross-cutting.md` §8) |
| **Estimated effort** | 3 SP |
| **Priority** | Low |
| **Sprint** | Post-MVP |

---

### TD-002 — Message broker and outbox pattern

| Field | Value |
|-------|-------|
| **ID** | TD-002 |
| **Description** | Adopt RabbitMQ (or equivalent) and apply the outbox pattern to the publishing service when an event gets a consumer that a requirement needs. Currently, no event is published in the MVP — consistency is handled by the saga only |
| **Reference** | ADR-007 Decision 5 (deferred), `pattern-guide.md` "Outbox Pattern: Deferred" |
| **Impact if not resolved** | Other contexts cannot react to business events (e.g. email on sale, analytics). Not a problem until a requirement asks for it |
| **Trigger to pick up** | A requirement appears that needs a context to react to a business event from another context |
| **Estimated effort** | 8 SP |
| **Priority** | Low |
| **Sprint** | Post-MVP |

---

### TD-003 — Per-product stock threshold

| Field | Value |
|-------|-------|
| **ID** | TD-003 |
| **Description** | Replace the global `LOW_STOCK_THRESHOLD` (default 5) with a per-product threshold stored in the `product` table. Currently a laptop and a cable trigger a low-stock alert at the same level |
| **Reference** | ADR-007 Decision 6, accepted cost |
| **Impact if not resolved** | False positives for high-volume products, missed alerts for low-volume ones |
| **Trigger to pick up** | The product catalog grows beyond a few dozen items, or the PO reports noise from irrelevant alerts |
| **Estimated effort** | 2 SP |
| **Priority** | Medium |
| **Sprint** | Post-MVP |

---

### TD-004 — JWKS endpoint for key rotation without redeployment

| Field | Value |
|-------|-------|
| **ID** | TD-004 |
| **Description** | Add a `GET /api/v1/auth/.well-known/jwks.json` endpoint to `synkro-auth-api` (RFC 7517) so that validating services can fetch the public key at startup or on a schedule, instead of receiving it as an environment variable. This enables key rotation without redeploying every service |
| **Reference** | ADR-006 (chose environment variable over JWKS); cross-cutting.md §5 "Future candidate" |
| **Impact if not resolved** | Key rotation requires redeploying every validating service with the new `JWT_PUBLIC_KEY`. Acceptable for the MVP (no real end users, frequent deployments) |
| **Trigger to pick up** | The system moves to a production-like environment with real users, or the team adopts automated deployments |
| **Estimated effort** | 3 SP |
| **Priority** | Medium |
| **Sprint** | Post-MVP |

---

### TD-006 — Operational monitoring for the shared instance and the MongoDB instance

| Field | Value |
|-------|-------|
| **ID** | TD-006 |
| **Description** | AT-002 (reopened in ADR-009) accepts the shared PostgreSQL instance as a single point of failure with mitigations: connection-pool sizing, CI GRANT verification, and operational monitoring. ADR-010 later created a second, equally single-instance point of failure for Sales on MongoDB (`risks.md` R-007). Candidate Collector/Prometheus/Grafana configuration and tool connectivity exist, but complete service/engine instrumentation, populated dashboards, alert delivery and protected durable security-log collection are not established (`13-operations/observability.md`) |
| **Reference** | ADR-009 "What must be watched", ADR-010 "Accepted cost", `overview.md` AT-002, `risks.md` R-001 and R-007 |
| **Impact if not resolved** | A slow query, connection leak, or Mongo instance issue would be detected only when a service starts returning 503, not proactively |
| **Trigger to pick up** | Before relying operationally on either engine/service; the infrastructure tools now exist |
| **Estimated effort** | 3 SP |
| **Priority** | Medium |
| **Sprint** | Sprint 12 review checkpoint; implementation scheduled by the team |
| **Owner / closing proof** | SantiagoPlazas2005 coordinates Infra/service owners. Actual exported request/pool/engine series, populated dashboards, safe triggered/recovered alerts, protected collection/retention and exact-root results; tool health alone is insufficient. |

---

### TD-007 — Confirm ADR-001 §1 is the section the frontend-framework register cell points to

| Field | Value |
|-------|-------|
| **ID** | TD-007 |
| **Description** | `05-architecture/decisions/README.md`'s register row for ADR-001 cites `§1` as the section ADR-008 and ADR-011 modify for the frontend framework decision. That number was inferred by elimination (every other section, §2 through §8, is independently identified by other rows) while fixing an earlier unresolved placeholder the instructor's bot flagged — it was never confirmed against ADR-001's literal heading text |
| **Reference** | HU-ARQ-26's PR discussion; `05-architecture/decisions/README.md` |
| **Impact if not resolved** | A low but nonzero chance the register cites the wrong section number in an otherwise-authoritative document |
| **Trigger to pick up** | Immediately — this is a two-minute check, not a scheduled item; whoever opens `ADR-001-architecture.md` next should confirm it in passing |
| **Estimated effort** | 1 SP |
| **Priority** | Low (quick to resolve, low impact, but easy to forget precisely because it's quick) |
| **Sprint** | Whenever ADR-001 is next opened for any reason |

---

### TD-008 — Ratify or revise the frontend test coverage thresholds

| Field | Value |
|-------|-------|
| **ID** | TD-008 |
| **Description** | `11-quality/testing-strategy.md`'s "Frontend tests" section sets coverage thresholds (85% for the host's client/session, 70% for portal components) as proposed defaults, lower than the backend's 80-90% — there was no existing frontend test suite to calibrate against when they were written, only a judgment call about UI code's different risk profile |
| **Reference** | `11-quality/testing-strategy.md`, "Frontend coverage thresholds" |
| **Impact if not resolved** | Minor — the thresholds are enforced in CI (`testing-strategy.md`'s frontend pipeline) whether or not the team has explicitly discussed them, so nothing breaks; the risk is only that an unreviewed number quietly becomes the permanent bar |
| **Trigger to pick up** | After the first portal (`HU-PRO-01`/`HU-PRO-02`) has a real test suite — revisit with actual numbers in hand instead of a guess |
| **Estimated effort** | 1 SP (a team discussion, not a code change) |
| **Priority** | Low |
| **Sprint** | After Cut 6's first frontend stories close |

---

### TD-009 — Recovery when no usable application administrator remains

| Field | Value |
|---|---|
| **ID** | TD-009 |
| **Description** | Decide and review recovery after all ADMIN accounts become unusable through deactivation, role changes or exceptional removal. ADR-014 initialization is not the authorized recovery path. |
| **Reference** | ADR-014 scope boundary; initial-administrator runbook |
| **Impact if not resolved** | Administrative user creation is unavailable; the initialization existence check has no lifetime marker and cannot infer historical ADMIN roles. |
| **Trigger to pick up** | Before an environment with real users needs administrative recovery, or immediately if every usable ADMIN is lost. |
| **Priority** | High before real operation |
| **Owner / next action** | AsolanoT coordinates with SantiagoPlazas2005; define a separately reviewed recovery authority/procedure before real-user emergency recovery. ARQ-28 does not authorize initialization as recovery. |
| **Status** | Pending decision; no recovery procedure or implementation claimed |

The ADR-014 downstream design documentation was merged through
[PR #220](https://github.com/code-corhuila/synkro-docs/pull/220), which closed
[HU-ARQ-27 — #219](https://github.com/code-corhuila/synkro-docs/issues/219).
[HU-DOCS-91 — #221](https://github.com/code-corhuila/synkro-docs/issues/221)
reconciles the remaining catalog and tracking records; that design alignment is
not deferred. TD-009 remains pending and outside HU-DOCS-91. Neither documentation
story supplies recovery implementation, schema migrations or executed Auth tests.

---



## Unresolved delivery discrepancies

> Reconciled in Week 12 by HU-DOCS-95/96. The six domain/contract items below remain open and are
> separate from accepted deferred improvements. Proposed implementation follow-up
> names are coordination proposals; no new GitHub issue or HU identifier is created.

### TD-012 — sale-and-detail-lifecycle-restoration

| Field | Value |
|---|---|
| **ID** | TD-012 |
| **Type / status** | Open delivery discrepancy; not accepted deferred work |
| **Description** | The storage validator and public SaleDetailResponse require active, but the domain lacks an independently supported detail lifecycle and decodeSale refuses inactive root sales/details. New details are encoded true. Reports filter inactive data through a different read path; that is not faithful aggregate restoration. |
| **Owner** | SergioAndres17 coordinates DOCS-95; proposed Sales implementation follow-up: JordanRG420, with domain/PO review. |
| **Reference / observed source** | [internal/adapter/out/persistence/sale_document.go](https://github.com/code-corhuila/synkro-sales-api/blob/f163eb60552e72f2f5716dd91cb227ae23aa8683/internal/adapter/out/persistence/sale_document.go); [internal/adapter/out/persistence/reports.go](https://github.com/code-corhuila/synkro-sales-api/blob/f163eb60552e72f2f5716dd91cb227ae23aa8683/internal/adapter/out/persistence/reports.go) |
| **Closing evidence** | A reviewed domain/lifecycle resolution plus regression evidence for inactive roots/details, mixed active states, frozen totals/prices, history and replay. Preserve stored facts; do not silently delete the flag, coerce true, discard lines or invent a domain attribute solely from storage. |
| **Priority / timing** | Resolve or explicitly review before claiming the affected acceptance/guarantee; planning of implementation belongs to the responsible team |
| **2026-11-14 reconciliation** | Stays an **open delivery discrepancy, not an accepted deferral**, and is unchanged by the Workflow/Products delivery. Its options A/B stay tied to a future annulment decision; no code, migration or test plan is added here. Current reports keep their `active` filters and no full sales lifecycle is claimed. FR-006 and NFR-009 stay PARTIAL. |

---


### TD-014 — auth-and-workflow-two-key-lock-overlap

| Field | Value |
|---|---|
| **ID** | TD-014 |
| **Type / status** | Implementation delivered and selected persistent-target acceptance verified; closure recorded by this reconciliation becomes effective on its main publication. No review approval is inferred. |
| **Description** | Legacy Workflow `09a1938` used an unrestricted UUID-folded pair that could overlap Auth refresh. Main `5497cb3` uses the fixed `WFLK` namespace (0x57464C4B) and the UUID-word XOR; Auth refresh 0x52544F4B and Auth initialization bigint are unchanged. Same-namespace hash collisions serialize unrelated sagas without aliasing their UUID rows. |
| **Owner** | AsolanoT coordinates Workflow/ARQ-28; proposed Auth follow-up: JordanRG420; SergioAndres17 owns the registry documentation. |
| **Reference / observed source** | [workflow-adapters/src/main/java/co/edu/corhuila/synkro/workflow/adapter/out/persistence/JdbcSagaStore.java](https://github.com/code-corhuila/synkro-workflow/blob/09a193866f05f3714a0bd1ad6d7559a9f00b3611/workflow-adapters/src/main/java/co/edu/corhuila/synkro/workflow/adapter/out/persistence/JdbcSagaStore.java); [auth-adapters/src/main/java/co/edu/corhuila/synkro/auth/adapter/out/persistence/jdbc/JdbcRefreshTokenStore.java](https://github.com/code-corhuila/synkro-auth-api/blob/e3ea374fbfb428e2583b5a776295e60b0e229696/auth-adapters/src/main/java/co/edu/corhuila/synkro/auth/adapter/out/persistence/jdbc/JdbcRefreshTokenStore.java) |
| **Closing evidence** | Merged owning implementation and its attributed test-first/source execution reports, plus [executed persistent-target evidence](../15-project-control/documentation-verification.md#workflow--products-delivery-reconciliation-hu-docs-98--2026-11-14). Scenario 3 includes actual refusal under legacy ownership, observed zero boundary before current container creation, two current executors, one unchanged lease across committed steps, one saga/reservation/sale/stock effect, retained history and full persistent restart. Application rollback was documented, not performed. |
| **Priority / timing** | Resolve or explicitly review before claiming the affected acceptance/guarantee; planning of implementation belongs to the responsible team |

---

### TD-015 — designed-circuit-breaker-is-not-implemented

| Field | Value |
|---|---|
| **ID** | TD-015 |
| **Type / status** | Implementation delivered and selected persistent-target acceptance verified; closure recorded by this reconciliation becomes effective on its main publication. No review approval is inferred. |
| **Description** | pattern-guide.md adopts per-participant Circuit Breakers and describes CLOSED/OPEN/HALF-OPEN; the earlier inspected release `09a1938` established only bounded timeouts/retries. *Delivered:* [ParticipantCircuit](https://github.com/code-corhuila/synkro-workflow/blob/5497cb31e2351dae8ed448101fbe882c023d99e1/workflow-adapters/src/main/java/co/edu/corhuila/synkro/workflow/adapter/out/http/ParticipantCircuit.java) and [CircuitProtectedParticipants](https://github.com/code-corhuila/synkro-workflow/blob/5497cb31e2351dae8ed448101fbe882c023d99e1/workflow-adapters/src/main/java/co/edu/corhuila/synkro/workflow/adapter/out/http/CircuitProtectedParticipants.java): Customers, Products and Sales circuits (Products reserve and release share one), threshold 3, cooldown 15 s, one half-open probe. Fail-fast is a private non-rejection failure and never compensation authority; state is neither persisted nor projected, and the four public saga statuses are unchanged. Tests: [ParticipantCircuitRemediationTest](https://github.com/code-corhuila/synkro-workflow/blob/5497cb31e2351dae8ed448101fbe882c023d99e1/workflow-adapters/src/test/java/co/edu/corhuila/synkro/workflow/adapter/out/http/ParticipantCircuitRemediationTest.java), [CircuitProtectedParticipantsRemediationTest](https://github.com/code-corhuila/synkro-workflow/blob/5497cb31e2351dae8ed448101fbe882c023d99e1/workflow-adapters/src/test/java/co/edu/corhuila/synkro/workflow/adapter/out/http/CircuitProtectedParticipantsRemediationTest.java) (historical results, not rerun in the persistent deployment). Delivery record: corrective PR #18 was test-first; the initial PR #17 wrote code before tests, a historical deviation not retroactively TDD-compliant. |
| **Owner** | AsolanoT coordinates the Workflow implementation/design reconciliation; SergioAndres17 maintains the pattern and contract references. |
| **Reference / observed source** | [workflow-adapters/src/main/java/co/edu/corhuila/synkro/workflow/adapter/out/http/HttpSaleParticipants.java](https://github.com/code-corhuila/synkro-workflow/blob/09a193866f05f3714a0bd1ad6d7559a9f00b3611/workflow-adapters/src/main/java/co/edu/corhuila/synkro/workflow/adapter/out/http/HttpSaleParticipants.java); [workflow-app/src/main/java/co/edu/corhuila/synkro/workflow/app/WorkflowComposition.java](https://github.com/code-corhuila/synkro-workflow/blob/09a193866f05f3714a0bd1ad6d7559a9f00b3611/workflow-app/src/main/java/co/edu/corhuila/synkro/workflow/app/WorkflowComposition.java) |
| **Closing evidence** | Merged owning implementation and its attributed test-first/source execution reports, plus [executed persistent-target evidence](../15-project-control/documentation-verification.md#workflow--products-delivery-reconciliation-hu-docs-98--2026-11-14). Scenario 3 includes actual refusal under legacy ownership, observed zero boundary before current container creation, two current executors, one unchanged lease across committed steps, one saga/reservation/sale/stock effect, retained history and full persistent restart. Application rollback was documented, not performed. |
| **Priority / timing** | Resolve or explicitly review before claiming the affected acceptance/guarantee; planning of implementation belongs to the responsible team |

---

### TD-016 — retry-classification-and-jitter-differ-from-policy

| Field | Value |
|---|---|
| **ID** | TD-016 |
| **Type / status** | Implementation delivered and selected persistent-target acceptance verified; closure recorded by this reconciliation becomes effective on its main publication. No review approval is inferred. |
| **Description** | Release `09a1938` retried HTTP 408 in addition to the approved network/429/5xx categories, and its delay was bound + random(0..bound/2), where bound=min(2000,100<<(attempt-1)); that was not full jitter. These were implementation deviations under Accepted ADR-015. *Delivered:* Workflow main `5497cb3` retries only classified transient transport I/O, request timeouts and HTTP 429/500/502/503/504; HTTP 408 is not retried; the delay is full jitter 0..min(2000, 100·2^(attempt−1)) ms, inclusive ([FullJitterRetryDelay](https://github.com/code-corhuila/synkro-workflow/blob/5497cb31e2351dae8ed448101fbe882c023d99e1/workflow-adapters/src/main/java/co/edu/corhuila/synkro/workflow/adapter/out/http/FullJitterRetryDelay.java), [HttpSaleParticipants](https://github.com/code-corhuila/synkro-workflow/blob/5497cb31e2351dae8ed448101fbe882c023d99e1/workflow-adapters/src/main/java/co/edu/corhuila/synkro/workflow/adapter/out/http/HttpSaleParticipants.java); tests [RetryPolicyRemediationTest](https://github.com/code-corhuila/synkro-workflow/blob/5497cb31e2351dae8ed448101fbe882c023d99e1/workflow-adapters/src/test/java/co/edu/corhuila/synkro/workflow/adapter/out/http/RetryPolicyRemediationTest.java), [FullJitterRetryDelayRemediationTest](https://github.com/code-corhuila/synkro-workflow/blob/5497cb31e2351dae8ed448101fbe882c023d99e1/workflow-adapters/src/test/java/co/edu/corhuila/synkro/workflow/adapter/out/http/FullJitterRetryDelayRemediationTest.java), historical results). A classified failure is not proof that a sale was rejected. |
| **Owner** | AsolanoT coordinates the correction and HU-ARQ-28 decision; SergioAndres17 reviews the documented classification. |
| **Reference / observed source** | [workflow-adapters/src/main/java/co/edu/corhuila/synkro/workflow/adapter/out/http/HttpSaleParticipants.java](https://github.com/code-corhuila/synkro-workflow/blob/09a193866f05f3714a0bd1ad6d7559a9f00b3611/workflow-adapters/src/main/java/co/edu/corhuila/synkro/workflow/adapter/out/http/HttpSaleParticipants.java); [workflow-app/src/main/java/co/edu/corhuila/synkro/workflow/app/WorkflowComposition.java](https://github.com/code-corhuila/synkro-workflow/blob/09a193866f05f3714a0bd1ad6d7559a9f00b3611/workflow-app/src/main/java/co/edu/corhuila/synkro/workflow/app/WorkflowComposition.java); accepted ADR-007 Decision 2 |
| **Closing evidence** | Merged owning implementation and its attributed test-first/source execution reports, plus [executed persistent-target evidence](../15-project-control/documentation-verification.md#workflow--products-delivery-reconciliation-hu-docs-98--2026-11-14). Scenario 3 includes actual refusal under legacy ownership, observed zero boundary before current container creation, two current executors, one unchanged lease across committed steps, one saga/reservation/sale/stock effect, retained history and full persistent restart. Application rollback was documented, not performed. |
| **Priority / timing** | Resolve or explicitly review before claiming the affected acceptance/guarantee; planning of implementation belongs to the responsible team |

---

### TD-017 — products-health-does-not-check-its-store

| Field | Value |
|---|---|
| **ID** | TD-017 |
| **Type / status** | Implementation delivered and selected persistent-target acceptance verified; closure recorded by this reconciliation becomes effective on its main publication. No review approval is inferred. |
| **Description** | The earlier public Products /health handler (`8c04934`) returned 200 liveness without consulting the store. *Delivered:* main [`918875b`](https://github.com/code-corhuila/synkro-products-api/tree/918875b9eadf80c465d0480f6eb1a6341c9b15d1) adds a bounded own-store probe behind an application port ([health.go](https://github.com/code-corhuila/synkro-products-api/blob/918875b9eadf80c465d0480f6eb1a6341c9b15d1/internal/application/usecase/health.go)) with 200/503 and the documented safe body; tests [health_test.go](https://github.com/code-corhuila/synkro-products-api/blob/918875b9eadf80c465d0480f6eb1a6341c9b15d1/internal/application/usecase/health_test.go), [health_integration_test.go](https://github.com/code-corhuila/synkro-products-api/blob/918875b9eadf80c465d0480f6eb1a6341c9b15d1/internal/adapter/in/httpapi/health_integration_test.go) and [postgres_health_integration_test.go](https://github.com/code-corhuila/synkro-products-api/blob/918875b9eadf80c465d0480f6eb1a6341c9b15d1/internal/adapter/out/persistence/postgres_health_integration_test.go) are historical disposable results (source report: 282 API top-level tests with 421 passing events, 89.9% global statement coverage), not rerun in the persistent deployment. Persistent operation passed: real PostgreSQL stop/restart, 200 → 503 → 200, safe body/logs and unchanged rows/volumes. Observed HTTP elapsed is 1.016 s; the original strict 1 s wall check failed. The unmodified owning test uses a 5 s functional bound, distinct from the 1 s store deadline. See [executed persistent-target evidence](../15-project-control/documentation-verification.md#workflow--products-delivery-reconciliation-hu-docs-98--2026-11-14). |
| **Owner** | HU-PRO-15 implementation: AsolanoT (verified #317 assignment); SergioAndres17 coordinates the retained data-documentation follow-up. |
| **Reference / observed source** | [internal/adapter/in/httpapi/handler.go](https://github.com/code-corhuila/synkro-products-api/blob/8c04934ae5b51417a0b88506cc59734ef7913e64/internal/adapter/in/httpapi/handler.go); [Cross-cutting health requirement](../05-architecture/cross-cutting.md#4-health-check-endpoints) |
| **Closing evidence** | Merged owning implementation and its attributed test-first/source execution reports, plus [executed persistent-target evidence](../15-project-control/documentation-verification.md#workflow--products-delivery-reconciliation-hu-docs-98--2026-11-14). Scenario 3 includes actual refusal under legacy ownership, observed zero boundary before current container creation, two current executors, one unchanged lease across committed steps, one saga/reservation/sale/stock effect, retained history and full persistent restart. Application rollback was documented, not performed. |
| **Priority / timing** | Resolve or explicitly review before claiming the affected acceptance/guarantee; planning of implementation belongs to the responsible team |

---


### TD-018 — products-physical-schema-conventions

| Field | Value |
|---|---|
| **ID** | TD-018 |
| **Type / status** | Open delivery discrepancy; not accepted deferred work. **Partially implemented (2026-11-14):** exactly two sub-items are delivered in DB main `9c52d77`; five differences stay OPEN with SergioAndres17 and **no review date** |
| **Delivered sub-items** | (1) The exact named UNIQUE `uq_stock_reservation_line_reservation_product` on `stock_reservation_line (reservation_id, product_id)` ([V018](https://github.com/code-corhuila/synkro-products-db/blob/9c52d7761d8a32f679261f71c76528f0b0ec9bd7/01_ddl/04_alter/V018__unique_reservation_product.sql)), which refuses with 23505 if duplicate pairs exist and never deletes or rewrites a row. (2) `products_reader`: NOLOGIN, no password, no membership, schema USAGE and SELECT on the seven business tables only (category, product, idempotency_key, stock_adjustment, stock_reservation, stock_reservation_line, stock_alert), never the ledger, with the effective creator's default grants ([V019](https://github.com/code-corhuila/synkro-products-db/blob/9c52d7761d8a32f679261f71c76528f0b0ec9bd7/03_dcl/00_roles/V019__products_reader.sql), [V020](https://github.com/code-corhuila/synkro-products-db/blob/9c52d7761d8a32f679261f71c76528f0b0ec9bd7/03_dcl/01_grants/V020__products_reader_grants.sql)). V001–V017 and the older U scripts are unchanged; no new domain field, reactivation, history rewriting, dropped inactive line or recalculated historical total. Historical disposable results (18 database tests, 10 CI blocks) are source-report evidence and were not rerun in the persistent deployment. The persistent target17→20 upgrade, zero-duplicate preflight, unchanged frozen values, rolled-back distinct-pair/duplicate probes and effective read-only/default-privilege checks all passed (creator `postgres`); see [executed persistent-target evidence](../15-project-control/documentation-verification.md#workflow--products-delivery-reconciliation-hu-docs-98--2026-11-14). |
| **Still OPEN (five)** | `ck_`/`chk_` constraint names; explicit primary-key names; FK RESTRICT convention; name-length checks; extra name/stock indexes. |
| **Description** | Products migrations use ck_ rather than the documented chk_ names, inline UUID PRIMARY KEY declarations with generated names, and foreign keys with implicit NO ACTION rather than explicit RESTRICT. The previously inspected V001–V017 baseline lacked products_reader and reservation/product uniqueness; V018–V020 now deliver those two corrections. Name-length checks and product name/stock indexes remain absent. The five retained differences are not implemented or waived by correcting documentation. |
| **Owner** | SergioAndres17 follows the five remaining differences, without a review date; AsolanoT owns the two delivered corrections under HU-PRO-15/#317. |
| **Reference / observed source** | [01_ddl/03_tables/V004__create_category.sql](https://github.com/code-corhuila/synkro-products-db/blob/043e485d16018fc4fb4cd60694c2a521c143ddbd/01_ddl/03_tables/V004__create_category.sql); [01_ddl/03_tables/V005__create_product.sql](https://github.com/code-corhuila/synkro-products-db/blob/043e485d16018fc4fb4cd60694c2a521c143ddbd/01_ddl/03_tables/V005__create_product.sql); [01_ddl/03_tables/V011__create_stock_reservation_line.sql](https://github.com/code-corhuila/synkro-products-db/blob/043e485d16018fc4fb4cd60694c2a521c143ddbd/01_ddl/03_tables/V011__create_stock_reservation_line.sql); [01_ddl/04_alter/V006__add_foreign_keys.sql](https://github.com/code-corhuila/synkro-products-db/blob/043e485d16018fc4fb4cd60694c2a521c143ddbd/01_ddl/04_alter/V006__add_foreign_keys.sql); [01_ddl/10_indexes/V007__create_indexes.sql](https://github.com/code-corhuila/synkro-products-db/blob/043e485d16018fc4fb4cd60694c2a521c143ddbd/01_ddl/10_indexes/V007__create_indexes.sql); [03_dcl/00_roles/V002__create_roles.sql](https://github.com/code-corhuila/synkro-products-db/blob/043e485d16018fc4fb4cd60694c2a521c143ddbd/03_dcl/00_roles/V002__create_roles.sql); [01_ddl/04_alter/V017__add_stock_after_to_stock_adjustment.sql](https://github.com/code-corhuila/synkro-products-db/blob/043e485d16018fc4fb4cd60694c2a521c143ddbd/01_ddl/04_alter/V017__add_stock_after_to_stock_adjustment.sql) |
| **Closing evidence** | Reviewed disposition of each difference against domain invariants and schema conventions, followed by additive forward migrations where required, matching rollback and fresh/upgrade/effective-permission tests. Never rewrite an applied migration or rename the documented source excerpt as though the old name never existed. Preserve existing data and verify duplicates before adding uniqueness. |
| **Priority / timing** | Resolve or explicitly review before claiming full physical-schema convention/enforcement compliance; no new HU or GitHub issue is created by this record |

---

### TD-019 — Deliver the required low-stock Worker job

| Field | Value |
|---|---|
| **ID** | TD-019 |
| **Type / status** | Unfinished required product scope — FR-004 Must Have; not accepted deferred improvement |
| **Description** | The original scheduler-only and daily-key deliveries are historical. Current main and the selected QA pin share the real run-scoped Products reconciliation job and shared work-budget correction. Two exact-root runs recorded Worker 5/5; this item remains open for explicit scope/evidence/review reconciliation, not because the job is wholly missing. |
| **Owner / next action** | SantiagoPlazas2005 implements [HU-WRK-02/#265](https://github.com/code-corhuila/synkro-docs/issues/265); AsolanoT coordinates [HU-ARQ-29/#287](https://github.com/code-corhuila/synkro-docs/issues/287). Worker PRs #23–#26 reached main with the later QA run-contract corrections. The [current acceptance/merge audit](infra-final-acceptance-2026-11-02.md) separates implemented behavior, real/controlled test scope and review gaps. Neither ADR adoption nor source promotion closes this item automatically. DOCS-98 reconciles final delivery evidence. |
| **Evidence / closing proof** | [Worker main](https://github.com/code-corhuila/synkro-worker/blob/8ccef730f849807809c5b11c135bc7cae3ce6342/cmd/worker/main.go); delivered real Products reads/alert effects, permissions, idempotent repeat/active-alert behavior, bounded failure and scheduler tests, plus integrated exact-lock proof. |

---

### TD-020 — Worker panic containment and cooperative timeout limits

| Field | Value |
|---|---|
| **ID** | TD-020 |
| **Type / status** | Open resilience limitation; not solved by a placeholder or documentation |
| **Description** | The promoted scheduler contains a panic per job run and records its failure. Timeout/cancellation remains cooperative: a job ignoring context can delay shutdown/next run beyond RunTimeout. That remaining limitation is not changed into hard termination by panic recovery. |
| **Owner / next action** | SantiagoPlazas2005 reconciles the actual containment/cancellation tests, safe failure visibility and remaining termination policy; see the [current source/acceptance audit](infra-final-acceptance-2026-11-02.md). |
| **Evidence / closing proof** | [Scheduler](https://github.com/code-corhuila/synkro-worker/blob/8ccef730f849807809c5b11c135bc7cae3ce6342/internal/adapter/in/scheduler/scheduler.go); reviewed containment/termination policy, injected error/panic/cancellation/non-overlap tests and real process evidence. Do not claim a hard-kill timeout. |

---

### TD-021 — Cross-tab session coordination

| Field | Value |
|---|---|
| **ID** | TD-021 |
| **Type / status** | Optional improvement outside Accepted ADR-016's per-tab guarantee |
| **Description** | Refresh single-flight and Sales intent ownership coordinate one tab only. Cloned/multiple tabs can race credentials; no cross-tab deduplication/refresh lock exists. |
| **Owner / trigger** | AsolanoT with Host/Sales owners; revisit on a confirmed multi-tab requirement or reproduced operational need. No new HU/ID is assigned. |
| **Closing proof** | Explicit reviewed policy (new modifying ADR if changing Accepted guarantees), ownership/expiry/race/reload tests across real tabs. Browser-local metadata must remain noncredential and cannot become an authorization boundary. |

---

### TD-022 — Persistent recovery and operational evidence

| Field | Value |
|---|---|
| **ID** | TD-022 |
| **Type / status** | Open operational readiness gap; disposable restore tests are delivered, persistent recovery is not established |
| **Description** | Root scripts restore exclusively disposable targets. Cross-engine consistency, persistent cutover, backup schedule/storage protection/retention and measured recovery objectives still need reviewed procedure and rehearsal. |
| **Owner / next action** | SantiagoPlazas2005 coordinates Infra/store owners; review at Sprint 12 and before persistent recovery/availability claims. TD-009 administrator recovery remains separate. |
| **Closing proof** | [Backup/recovery](../13-operations/backup-and-recovery.md): explicit operator/approval, compatible engine/schema/image versions, consistent checkpoint/saga reconciliation, protected completed backups, verified restored data/grants and measured recovery time/loss on an authorized rehearsal. |

---

## Resolved items

| ID | Description | Resolved in | Date |
|----|-------------|-------------|------|
| TD-005 | Rename DDL schema prefixes to `<domain>_schema` | HU-DOCS-71 (`models.md`) | 2026-10 |
| TD-010 | Host/session policy accepted; runtime/publication evidence separate | ADR-016 / HU-ARQ-28 | 2026-10-25 |
| TD-011 | Token-class policy accepted; no new JWT revocation mechanism | ADR-017 / HU-ARQ-28 | 2026-10-25 |
| TD-013 | Saga decision accepted; TD-014/015/016 were implementation gaps — since delivered in Workflow main `5497cb3`, with TD-014 fleet evidence verified and documentation main publication pending | ADR-015 / HU-ARQ-28 | 2026-10-25 |

---

### TD-010 — Formalize the browser renewal policy

| Field | Value |
|---|---|
| **ID** | TD-010 |
| **Description** | ADR-016 now formalizes proactive renewal, the 60-second margin, one-flight coordination, session identity and the bounded Sales journal. The explicit project decision accepted it on 2026-10-25. |
| **Reference** | [Renewal policy proposal](../07-api/authentication.md#renewal-policy-proposal-and-decision-status); [ADR-016](../05-architecture/decisions/records/ADR-016-host-session-renewal-and-operation-recovery.md); the former unregistered proposal has a record. |
| **Impact if not resolved** | Policy authority is resolved; code coverage and PR publication still need their own evidence. |
| **Trigger to pick up** | Before relying on this policy as accepted architecture for production implementation. |
| **Owner / priority** | AsolanoT coordinates; SergioAndres17 and SantiagoPlazas2005 review / High before architectural reliance |
| **Status** | Resolved policy decision — Accepted ADR-016, 2026-10-25. Explicit project decision and subsequent publication through PR #259 (main d43e1cf); no individual reviewer approval or new runtime execution inferred |

---

### TD-011 — Clarify reuse detection and stateless JWT revocation

| Field | Value |
|---|---|
| **ID** | TD-011 |
| **Description** | Accepted ADR-017 records the precise stored-refresh versus person/service JWT boundary, matching the observed rotation/reuse/logout paths without inventing immediate JWT revocation. |
| **Reference** | [Refresh flow and revocation boundary](../07-api/authentication.md#refresh-token-flow), security policy, Auth logout/refresh contract and [ADR-017](../05-architecture/decisions/records/ADR-017-refresh-reuse-and-jwt-revocation-boundaries.md). |
| **Impact if not resolved** | Tests or implementations may promise immediate rejection of an already-issued JWT without an adopted mechanism. |
| **Trigger to pick up** | Before implementation tests assert broad revocation effects. |
| **Owner / priority** | AsolanoT coordinates; SantiagoPlazas2005 reviews security and SergioAndres17 contracts / High before security guarantees |
| **Status** | Resolved policy decision — Accepted ADR-017, 2026-10-25. No immediate JWT revocation mechanism or schema is introduced; runtime/approval evidence remains separate; architecture publication is PR #259 |

---

### TD-013 — publish-the-saga-safety-decision

| Field | Value |
|---|---|
| **ID** | TD-013 |
| **Type / status** | Resolved architectural decision; implementation gaps remain separate |
| **Description** | Delivered caller/input replay and evidence-based rejection/recovery differ from ADR-007 Decision 2's blanket business-4xx compensation wording. ADR-015 is Accepted on 2026-10-25 with exact modifications of ADR-007 Decisions 1/2/4; its predecessor file remains immutable. |
| **Owner** | AsolanoT owns HU-ARQ-28/#254; SergioAndres17 reviews saga/contracts and SantiagoPlazas2005 reviews security/operation for ARQ-28; JordanRG420 remains the DOCS-95 peer reference. |
| **Reference / observed source** | [workflow-core/src/main/java/co/edu/corhuila/synkro/workflow/application/usecase/RegisterSale.java](https://github.com/code-corhuila/synkro-workflow/blob/09a193866f05f3714a0bd1ad6d7559a9f00b3611/workflow-core/src/main/java/co/edu/corhuila/synkro/workflow/application/usecase/RegisterSale.java); [workflow-adapters/src/main/java/co/edu/corhuila/synkro/workflow/adapter/out/http/HttpSaleParticipants.java](https://github.com/code-corhuila/synkro-workflow/blob/09a193866f05f3714a0bd1ad6d7559a9f00b3611/workflow-adapters/src/main/java/co/edu/corhuila/synkro/workflow/adapter/out/http/HttpSaleParticipants.java); [ARQ-28](https://github.com/code-corhuila/synkro-docs/issues/254) |
| **Closing evidence** | Explicit 2026-10-25 project acceptance recorded with exact replaced sections and reciprocal register references. TD-014/015/016 remain open for their implementation evidence; publication is verified through PR #259; individual review/check compliance is not inferred from merge. |
| **Priority / timing** | Architectural choice resolved; do not infer implementation completion, required CI or merged publication |

---

## Correlations

- Risk register (risks these items mitigate) → `15-project-control/risks.md`
- Architectural technical debt table → `05-architecture/overview.md` §8 (AT-001 to AT-006)
- Planned evolution → `05-architecture/overview.md` §9
- Architecture decisions that originated these items → ADR-005, ADR-006, ADR-007, ADR-009, ADR-010, ADR-011
- Pattern evaluation → `05-architecture/pattern-guide.md`
