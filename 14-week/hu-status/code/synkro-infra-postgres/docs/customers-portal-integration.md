# HU-INF-02 approved Customers integration and review gates

Current consolidation: [final technical review and provenance](final-technical-review.md). This supersedes historical review-size/remaining-owner assessments below without rewriting their execution records.

Starting published infrastructure commit: `b8627f92c96f1eee80ae1cc1383c03b4c7943eb0`. Continuation stays on `feat/postgres-bootstrap-and-root-composition`. All original implementation commits and approved pins remain ancestors/preserved. Only two dependency revisions change.

| Owner | Approved delivery reported by user | Resulting develop merge pinned | Merge CI |
|---|---|---|---|
| Customers Portal | [PR #2](https://github.com/code-corhuila/synkro-customers-portal/pull/2), feat/customers-management-portal | `1f322bbf19764c074dbb3950f118742a71a669d2` | [38342232344 SUCCESS](https://github.com/code-corhuila/synkro-customers-portal/actions/runs/38342232344) |
| Host | [PR #13](https://github.com/code-corhuila/synkro-front/pull/13), feat/customers-portal-integration | `3d734d39ef15075080704ef3d8b976531e46acd2` | [38342382606 SUCCESS](https://github.com/code-corhuila/synkro-front/actions/runs/38342382606) |

GitHub confirms MERGED to develop and exact merge/CI SHAs. GitHub returned no submitted review records for these PRs; owner approval is supplied by the user, not an invented review signature. PR CI also passed (Host 38342304497; Customers 38342052946). Host's approved PR #12 merge `0e4b8ac7768a1416bdf9513f78a21054e4c22e69` is an ancestor and its 2s Sales connect/resolver bounds, controlled 502/no-store and asset route remain present. No later unreviewed develop head was substituted. All other 15 dependency pins, documentation pin and protected lock remain unchanged.

Canonical committed lock SHA-256: `bd6a5780ef7be3d49578393542e3cfcb7018bb5f275ad89eccd7ab31049ac55c`. Archived outer Windows checkout digest: `f43a5b1f375074f70e63e08b75df2474f3f5d5bcdb39084fa692b54b2490797d`; [line-ending clarification](evidence/customers-integration-2026-10-13/lock-digests.json). Full executed dependencies are listed in the sanitized manifests, not inferred from original checkout HEADs.

## Exact affected evidence

- [Four portals, owning coverage/builds and strict isolated audit](evidence/customers-integration-2026-10-13/isolated-portals.json): root `6a3621b8a4ff5b7e7bff09c45fdcfba85ca034de`, suite exit 0, audit/outer cleanup PASSED. Auth 10 JS/1 CSS, Products 8/1, Sales 8/1, Customers 2 JS with embedded styles and no external CSS. Every compiled dependency fetched; owning Angular package tested with its actual coverage command. Sales standalone / and prefixed /remotes/sales/ remain verified. Customers stable entry is /remotes/customers/remoteEntry.js. Both outages yield bounded 502/no-store; Host/deep links/Products remain accessible, then full asset recovery passes.
- [Actual browser acceptance](evidence/customers-integration-2026-10-13/browser-result.json): root `13e0422cf80ec46bbb416cd1f61846ee1173aca1`, Chromium 156.0.8078.4, exact ten owning merge snapshots. Actual Host/Gateway/Auth/Customers API/PG, no API doubles. Real login, creation/detail/replacement/search/logical deletion, role permissions, uncertain-write same-key replay, deep-link refresh/back/forward, mobile, stable assets and no uncaught errors PASS. Warm Sales 502 in 2.005s; Customers 502 in 2.004s; actual browser retry/recovery PASS without reload. [Parent run](evidence/customers-integration-2026-10-13/native-full-and-browser.json) is overall exit 1 because its separate root startup failed, not because browser passed incompletely. Audit/cleanup PASSED, zero fallback removals.
- All 17 protected owner baselines and full required-delivery gate PASS on native clean snapshots. Initial Windows-to-Linux file-copy preparations were rejected as dirty before engine tests; fresh native clones from an independent read-only object-source volume resolved preparation without altering source worktrees or global Git configuration. These preparation failures are not platform results.
- Windows discovery before CI-only correction: 76 tests PASS; Linux discovery retains two explicit Windows-only skips. New regression commits precede implementation; exact suite selection failed before real full-root/browser orchestration was added.

## Reproduced root secret defect and correction

[Red and diagnosis](evidence/customers-integration-2026-10-13/secret-diagnosis.json), root `7aaf5ed72cf5ce2d7b4a8c0dffb80f3d25c47de0`: Mongo healthy, PG unhealthy; official PG drops privileges before role bootstrap. Application-owned mode-0600 inputs at uid 100 are not readable by postgres. Actual `test -r` probes for all five mounted role/admin inputs returned false; bootstrap reports missing readable AUTH_APP_PASSWORD_FILE. No passwords/logs published.

`postgres/entrypoint.sh` stages read-only input bytes as postgres-owned mode-0400 files in an exclusive memory-backed directory (0700), updates only container *_FILE paths, then delegates to the unchanged official entrypoint. Original mounts/files/modes and historical bootstrap SQL remain untouched; no credentials in argv, images or persistent secret copies. Full model still exposes no database ports. A missing/unreadable input fails explicitly. Static checks include the adapter. ShellCheck's SC2015 guard observation was corrected with explicit if; no disable directive.

Root `0798ba3b7a82f3ef1a8a9f29489aa2b509d8933d` then passed empty PG/Mongo bootstrap/PRIMARY, initial/repeated owning migrations and permissions: Auth17/Products17/Customers7/Workflow5, repeat unchanged; real Sales runner twice. Complete image build succeeded. Its health wait failed because the new test fixture omitted published RATE_LIMIT_PER_SECOND, so Gateway could not render its rate directive. This is a fixture contract correction, not evidence of an Auth business defect. The corrected fixture uses the published 20 value and preserves its 150s health limit.

The affected PostgreSQL suite passed initial/manual/no-op bootstrap, failure propagation, all histories and real cross-domain permissions, then its native Linux Workflow fixture failed: protected input owner did not match published synkro uid100. Fixture ownership now matches the owning image without broadening file mode. Prior failed suite and cleanup are retained in [evidence](evidence/customers-integration-2026-10-13/postgres-before-fixture-correction.json). Corrected results follow below.

## Confirmed Customers JDBC configuration defect

[Sanitized diagnosis](evidence/customers-integration-2026-10-13/customers-jdbc-diagnosis.json): root `95166bada5005e0575667a38accb1698f3f0ab62` started all other required services, but Customers API exited 1 with the fixed message `Invalid JDBC properties`; its secret file was readable. The approved owner datasource permits connectTimeout <=3 and socketTimeout <=10. Root default and all three examples incorrectly supplied 5/60.

Regression `test_customers_configuration.py` failed for default/dev/qa/main before the correction (`cc71d2c...`). Fix `ec74e1e...` changes only Customers URL values to 3/10 in the override, examples and full-root fixture. Auth/Flyway timeouts and all suite deadlines remain unchanged. The regression now passes; the affected complete-root scenario is revalidated with unchanged approved pins. No Customers owner implementation or credential policy changed.

Corrected PG subset on `66bd143610d3bc6de029589a6925422a3543f58f`: [all five affected suites PASS](evidence/customers-integration-2026-10-13/postgres-green.json), exit0, strict audit/outer cleanup PASS with zero fallback removals. This includes owning Workflow health, bad-auth/stopped-PG bounds, legacy/checksum rejection, persistence, sequential volume isolation and actual backup/restore. Original ShellCheck and fixture failures remain preserved, not relabeled.

A subsequent root run spans 05:01-10:10 UTC and failed at Sales repeated migration. Cause is unconfirmed; the long wall-clock interval is not proof of a Mongo defect or a successful full lifecycle. [Failure and cleanup](evidence/customers-integration-2026-10-13/root-prolonged-interval-failure.json) are retained; another bounded root run is recorded separately.

## Review and policy blockers

No missing Customers owner package remains. Complete root runtime/restart results are separate from browser delivery. Independent full Mongo lifecycle and fully real Workflow saga evidence from earlier approved-pin runs is retained, not freshly rerun. This change affects PG secret adaptation; affected PG checks are rerun.

PR #2 remains DRAFT/NOT READY for its unsplit review: current code exceeds mandatory 400 lines excluding tests. [Corrected reference inventory](branch-review-inventory.md) preserves all histories and existing technical review cuts. No exception, new PR, squash, rebase, force-push or delete. After those cuts' individually reviewed normal merges, incorporate develop normally into the retained feature branch, then measure its true remaining diff. A hypothetical final-cut tree comparison is not current PR approval.

The [local-method proposal](local-integration-approval-proposal.md) remains UNAPPROVED. Team/acceptance owner must explicitly record venue substitution, equivalent scenarios, exact approved root/lock/CI packet, independent peer reproduction, sanitized evidence and ownership/cleanup audit. Separate synkro-docs review (ariel5253 where main policy applies) and actual required-check mapping remain necessary; no settings or docs-repository files changed. Automatic CI proves common/unit/static/primary protection only. Authenticated private integration NOT RUN: fresh secret-name metadata is empty; no repeated guaranteed retrieval failures. If that route is selected, approved owner supplies limited Mongo Contents:Read access through the Actions secret; no value is requested/read/copied/published.

HU #239 remains OPEN. This report does not grant a validation or size exception and does not declare full HU acceptance.

## Corrected complete-root result and current INF-PG matrix

[Final real root result](evidence/customers-integration-2026-10-13/root-green.json): committed root `ec74e1efba2b9124f8df7531dfdc368d4a0ea9ef`, unchanged approved lock digest above, 2026-10-13T10:20:52Z-10:25:11Z. Actual full root suite exit0 and strict audit/outer cleanup PASS, zero fallback removals. Complete model22 includes deliberate tooling; all non-tooling services start. Empty PG and Mongo PRIMARY, all owning initial/repeated runners, independent histories and domain permissions PASS. Actual initial ADMIN CLI, public Gateway login, Auth-issued Workflow/Worker identities, Auth/Customers/Products/Sales/Workflow health, Worker running under its published non-HTTP contract, Host Customers deep link and full PG/Mongo restart/data persistence PASS. No mandatory include or check was bypassed; owning images/runners remain unchanged. The Grafana fixture follows published uid472; application inputs follow uid100; file modes stay private.

Publication retains the exact engine/browser/PG SHAs above. The later root-only CI planner correction changes prerequisite metadata, not runtime composition or owning suites; its regressions and CI are separate. No final publication SHA is relabeled as an executed engine SHA. Independent Mongo lifecycle, real saga and recovery suites retain their earlier recorded SHAs and evidence and were not rerun. Full root and real-browser evidence are complementary executions, not a newly executed all-19-suite manifest. This distinction remains explicit for validation-policy/peer review.

| Criterion | Technical evidence | Remaining scope / provenance |
|---|---|---|
| INF-PG-01 | PASSED | Fresh complete-root PG/Mongo empty initialization and PRIMARY |
| INF-PG-02 | PASSED | Fresh PG repeated/manual bootstrap and owning migrations; prior complete Mongo lifecycle retained, historical timeout not erased |
| INF-PG-03 | PASSED safeguards | Fresh missing-secret/SQL failure, malformed snapshots/ownership regressions; all mandatory delivered-file prerequisites now PASS |
| INF-PG-04 | PASSED | Fresh complete-root restart and PG data; affected PG sequential environment isolation; prior Mongo data/lifecycle evidence retained |
| INF-PG-05 | PASSED | Fresh Auth17/Products17/Customers7/Workflow5 independent histories, second execution no changes; actual Sales runner twice |
| INF-PG-06 | PASSED | All17 protected pins/primary unchanged, actual checksum/public-history refusal |
| INF-PG-07 | PASSED | Fresh four-domain permissions and real Customers browser/API role checks; prior real Sales authorization retained |
| INF-PG-08 | PASSED technical | Fresh PG bad-auth/stopped bounds and current full service health; prior Mongo negative lifecycle retained; actual Sales/Customers outages <=15s |
| INF-PG-09 | PASSED technical | Fresh complete root build/start/health, four owning portal builds/assets and actual browser navigation/recovery |
| INF-PG-10 | PASSED technical | Fresh complete model, internal portal ports/platform, restricted app identities, actual private input/staging contract and no database exposure |
| INF-PG-11 | PASSED technical | Fresh actual PG backup/restore and full engine restart; previous complete Mongo/Sales restore evidence retained |
| INF-PG-12 | BLOCKED acceptance | Automatic publication CI recorded separately; review-size compliance, independent peer review/reproduction, explicit local-method adoption or retained private integration, separate reviewed documentation |

## Concrete next actions

| Gate | Responsible | Action |
|---|---|---|
| Oversized current PR #2 | AsolanoT/team reviewers | Review the preserved ten validly named cuts in order with actual bases, applicable checks and normal merges. Then incorporate develop normally into the retained original feature branch, remeasure its remaining diff and obtain peer review. No PR created/merged here. |
| Validation venue adoption | Acceptance owner/AsolanoT/team | Record an explicit decision on the linked proposal, reviewer/date and equivalent scenarios; independently reproduce the approved root/lock packet. Green local/automatic results alone are not approval. |
| Private route if retained | Repository owners | Configure approved limited Mongo Contents:Read Actions credential, prove exact private retrieval and run explicitly dispatched integration; no repeat while access remains absent. |
| Documentation/DoD | synkro-docs owners, ariel5253 where main review applies | Separate reviewed traceability/deployment/testing-method change and required acceptance evidence; infrastructure handoff prepared without modifying that repo. |
| Whole-HU closure | Story/acceptance owners | Reconcile technical evidence and mandatory review/CI/policy/documentation; keep #239 OPEN until all recorded. |

**NOT READY for the current unsplit PR #2; technical integration is available for review. HU-INF-02 remains OPEN and is not declared fully accepted.**

Final [cleanup audit](evidence/customers-integration-2026-10-13/cleanup-audit.json) verifies zero containers/volumes/networks for all recorded execution owners, private snapshots/raw diagnostics removed and only their unique temporary runner tags removed. Public base images/build cache remain. No shared environment, foreign image tag or original sibling was deleted/reset.

## Automatic CI root-only planner regression

[Initial exact-SHA push/PR runs](evidence/customers-integration-2026-10-13/automatic-ci-red.json) on `2db69ad0bd4490492f80bbb4d91cf86bd849feda`: common-file job PASS, contracts unit step FAILED, subsequent syntax/ShellCheck/primary-protection steps SKIPPED. The original strong assertion revealed that `suites()` derived complete prerequisites from directories present locally; a root-only CI checkout erased Host/Customers requirements. Main execution's explicit locked-name extension protected actual runs, but plan construction itself was incomplete.

Regression `74764d6...` creates an owned root-only layout with the real immutable lock and no sibling folders; it FAILED before the fix. `5a785d3...` derives complete requirements directly from the validated committed lock and removes redundant main-only extension. Existing owner assertions are unchanged; the original domain-plan fixture now supplies that required real lock metadata. No private fetch, skip, ignored error or broad workflow permission was added. Runtime suites/configuration are byte-identical to their already tested revisions; repeat engine validation is unnecessary for this metadata fix. Final automatic CI and regression discovery are recorded in the publication close-out.

Canonical lock regression `1a1ca29...` failed before implementation; `448839c...` hashes raw Git blob bytes and records checkout digest separately. Approved revision objects are identical; no pin changed. Historical manifests retain their observed values with the explicit clarification above. This affects metadata reproducibility, not the executed engine/application code.

Two necessary corrective review variants replace historical cut1/cut8 heads in the sequence without moving their aliases: [bases, exact SHAs and 329/148-line metrics](evidence/customers-integration-2026-10-13/corrective-cuts.json). Their critical files equal the tested canonical source; separate cut CI/approval remains required. The owned clean worktrees were removed after publishing, while all branches/commits remain. Full review and method approval are still pending.

Final committed verifier regressions: 78 Windows tests PASS on `448839c...`; Linux CI retains the two explicit Windows-only skips. Runtime Compose/env/PG files and engine/browser/PG suite implementations are unchanged from their executed revisions after the metadata-only corrections. The current evidence packet requires peer review/reproduction; it is not a new full-19-suite run or a policy approval.

## Host account-menu compatibility — HU-FE-11

The locked Host now exposes logout as a menu item inside its account menu. The private
Customers browser adapter follows that real UI at the three existing role transitions
when the locked Host has the sidebar component. Older Host snapshots retain the owner's
original direct-button flow. Require exactly three known source anchors and reject drift.
Keep every login, role authorization, route, outage and recovery assertion, and keep the
owner script immutable. No direct logout API shortcut or substituted response is used.
Design and failing behavior tests precede the adapter change; exact-selection browser
acceptance is required after promotion. This change does not claim story closure or CI.
