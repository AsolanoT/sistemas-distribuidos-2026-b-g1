# Infra Final Acceptance — PostgreSQL Root Candidate, 2026-11-02

> Sub-scope of HU-DOCS-98/#266 (final publication/closure reconciliation). This
> record reconciles the exact-candidate local and independent acceptance of the
> PostgreSQL Infra root dated 2026-11-02. It does **not** close HU-DOCS-98/#266,
> does **not** close HU-INF-02/#239, does **not** promote any branch, create a
> tag, grant codeowner/main approval, or record PO/instructor acceptance. Those
> remain separately attributable decisions tracked where they already live
> (`04-requirements/user-stories.md`, `10-devops/releases/2.0.0.md`, this file's
> [Method decision](#9-method-decision) section).

---

## 1. Purpose and scope

PostgreSQL Infra (`synkro-infra-postgres`) produced a new candidate root after
the Week 12 snapshot recorded in [`10-devops/releases/2.0.0.md`](../10-devops/releases/2.0.0.md).
That candidate was executed twice, independently, with matching exact Git
identity and matching outcomes. This record is the catalog entry for that
reconciliation: identity, the two-run comparison, the confirmation this
project received, the post-run archive incident, preserved history, the
current cross-component state as reported, and the explicitly adopted method and its retained limits. Evidence lives in `synkro-infra-postgres`,
`docs/evidence/final-independent-2026-11-02/` (branch
`fix/portal-diagnostics-and-browser-isolation`). Its three review PRs
(`synkro-infra-postgres` #40/#41/#42) merged to `develop`/`qa`/`main`
respectively on 2026-11-02; required `main`-branch codeowner approval was not
observed on the merged head — see
[§11](#11-post-merge-reconciliation-2026-11-02) and
[§7](#7-what-this-record-does-not-establish).

## 2. Verified candidate identity

| Field | Value |
|---|---|
| Candidate root | `1860d22ba026a1ccb67cf5dfa02bfcbc5db5b593` |
| Candidate tree | `88fe440076d38b8191dfdb2e301e9a221bb6ca12` |
| Dependency lock SHA-256 | `241eae7136c23f96c336959c39ffba184f16351bb768e873cc6beccaf5a56c28` |
| Baseline main at candidate time | `603f21610ad88159abe6a0dc4ddb0c91db4f03a2` (lock matches this baseline) |
| Evidence path | `synkro-infra-postgres/docs/evidence/final-independent-2026-11-02/` |
| Evidence branch | `fix/portal-diagnostics-and-browser-isolation` (merged through PRs #40–#42; review-compliance and release gates remain separately recorded) |
| Changed files versus baseline | `docs/owner-module-recovery.md`, `scripts/verify_local.py`, `tests/customers_browser.py`, `tests/fixtures/portal_delivery_phase.py`, `tests/portal_delivery.py`, `tests/test_customers_browser_snapshot.py`, `tests/test_portal_delivery_phase.py` |

The candidate keeps all seventeen owner pins from its verified November 2 baseline,
including Sales DB at `344d917264bbb5ad17c40d2e3a33f217a7a94866` (the released
tag, not the previously selected `9cfbde7` revision). No pin was moved to
reach the result in [§3](#3-local-acceptance-and-independent-reproduction); see
[§6](#6-current-cross-component-state-as-reported) for Worker and Products
Portal, which are unchanged by this candidate and tracked separately.

## 3. Local acceptance and independent reproduction

Both runs used the identical root, tree and lock above, with scope `full`,
and reused their own declared caches — neither is a cold build.

| Item | Codex (local) | Jordan Ramirez Gallego (independent) |
|---|---|---|
| Outer run | `run-6e4c20261f2c4dbf9e8961b8f51b88c0` | `run-6b9245c272084dfe8b925bed1dece1b1` |
| Inner run | `run-05ba884cf06745e5aa95b20d03cf6255` | `run-7c54ae68f4b0425189fc6942ca9217f1` |
| Suites | 21/21 PASS | 21/21 PASS |
| Worker | 5/5 | 5/5 |
| Sales registration browser | 7/7 | 7/7 |
| Customers browser | PASS | PASS |
| Inner exit | 0 | 0 |
| Export | PASSED | PASSED |
| Inner/outer cleanup | PASSED | PASSED |

Jordan's seven received public files (`composition-model-result.json`,
`customers-browser-result.json`, `full-root-result.json`,
`isolated-run.json`, `manifest.json`, `report.md`,
`sales-registration-browser-result.json`) were checked against the immutable
lock and the product privacy checker; all seven passed and their SHA-256
values and the received archive hash are recorded in `independent-validation.json`; `artifact-hashes.json` separately indexes the publication artifacts. No
test was rerun to produce this comparison — it reconciles two already-executed
reports.

Sales DB's exact-ref agreement, open in the Week 12 snapshot
(`10-devops/releases/2.0.0.md` §"Candidate composition and owner differences"),
is resolved for this candidate's own pin selection: it keeps the released
`344d917` pin rather than moving it, and `sales-runtime` is part of the 21/21
passed result above. This does not retroactively change the Week 12 snapshot,
which remains historical evidence of a different candidate state.

## 4. Confirmation and its exact authority

Jordan Ramirez Gallego's confirmation and authorization of the independent
report was relayed to this record by the project user on 2026-11-02. This is
a **relayed personal confirmation**, not a handwritten or digital signature, a
Pull Request review, codeowner approval, or acceptance of a replacement
validation method. Full detail, including what the originally received
English report covered and what checksums it named, is recorded in
`synkro-infra-postgres/docs/evidence/final-independent-2026-11-02/confirmation-and-incident.md`
and is not duplicated here.

## 5. Post-run archive incident

After both runs completed, the operator reported accidentally deleting
`zip-extract/evidence` and `zip-extract/changes` from a temporary extracted
copy of the received package, then restoring them from the intact original
ZIP. The report names two restored-file checksums
(`scripts/verify_local.py` and `tests/portal_delivery.py`), matching the
values recorded in `candidate-selection.json` — not a claim of byte-for-byte
equivalence against every temporary extracted entry, and not a full
restoration audit. The deletion happened after execution and did not alter
the private source clones or the received run artifacts in [§3](#3-local-acceptance-and-independent-reproduction).
Nothing supplied here requires repeating the acceptance solely because of
this temporary-copy incident.

## 6. Current cross-component state as reported

The following published references were inspected on 2026-11-02 through repository refs and source-tree comparison. Commit identity and source-tree equality are recorded separately.

| Component | State |
|---|---|
| `synkro-infra-postgres` | As of 2026-11-02, after PRs #40/#41/#42 merged: `develop` `6cc14c4c78274d8360c587b59ad57bc57da2dcf2`, `qa` `d6b40425f4cdba4d92ae6e95ef4178edd34e6e74`, `main` `fc40ed745db23b89734ee2f45201c2594a3c5839` — all three now share tree `798c0e188a4cd222713dbddaeb44575e91f2107b`. Compared with the executed candidate tree `88fe440076d38b8191dfdb2e301e9a221bb6ca12` ([§2](#2-verified-candidate-identity)), the only difference is the new evidence-catalog files added under `docs/evidence/final-independent-2026-11-02/`; pre-existing source/configuration/lock blobs are unchanged. See [§11](#11-post-merge-reconciliation-2026-11-02) for merge/review detail |
| `synkro-sales-api` | PRs #30/#31/#32 merged; `main` `80e10b3578992f94cf696c1d079b424888fee6da`; pin `c355ce0742163af3563054ab6caa9985ae7599db` preserved; 14 delivered tags plus 3 explicit candidate selections retain their identities |
| `synkro-products-portal` | `main` `3a819f8c4bfd8b9205efee3848f5cbf5461960b1`, annotated tag `v2.0.1`; its tree is identical to the candidate pin `ab83beadb61680b3ff2737f435cf49b5066f0076` — same content, different commit identity |
| `synkro-worker` | As of 2026-11-02, after PRs #23–#26 merged in order to `main`: `main` `799c8250c21da4446a0c1578a18fa30a397f1001`, sharing tree `16b31e7815b1b91fc932a02273921873ff031f27` with QA head `82891eeb0c8560eedf149336366746b14289cb3f` and the previously selected candidate pin `9e56383d328866f962abddee8fae45322aff5aa8` — same tree, three different commit identities. `main` now carries the bounded alert run-loop, Products HTTP transport and Products gateway source validated on the candidate/QA side. That source includes ADR-018 run-scoped keys, valid-RESOLVED pending reconciliation and the separate shared-work-budget correction, confirmed by the immutable-source inspection below. HU-WRK-02/#265 remains open for its own scope/evidence/review/release reconciliation. See [§11](#11-post-merge-reconciliation-2026-11-02) |

After the later user authorization, annotated v2.0.0 tags were published on both verified main commits; the release record below supersedes the earlier no-tag observation. The tree equality above is a merge-content fact, not a
re-executed test run: the 21/21 independent result in
[§3](#3-local-acceptance-and-independent-reproduction) was produced against
candidate root `1860d22ba026a1ccb67cf5dfa02bfcbc5db5b593` before these merges,
not against a freshly run `main`.

## 7. What this record does not establish

- It does not close HU-INF-02/#239, HU-DOCS-98/#266, or HU-WRK-02/#265.
- It does not record main/qa persistent environment provisioning, a measured
  cold build, RTO/RPO, or any staffed SLA.
- It does not add product features; the changed files in [§2](#2-verified-candidate-identity) are test/tooling/docs, not new business behavior.
- It does not establish that the private CI/QA provisioning path (Option A
  below) was exercised; it was not tested by either run in [§3](#3-local-acceptance-and-independent-reproduction).
- The received archive has no host before/after baseline inventories; the
  host comparison and outer-process exit are reported and confirmed, not
  independently reproduced here.
- It does not waive required checks, CODEOWNERS approval, or main review for
  any repository.

## 8. Preserved history (not relabeled)

| Root | Scope | Suites | Result |
|---|---|---|---|
| `cc3593372170a609b96b3393454794c27ed82ea3` | full | 19/21 | FAILED: `auth-db-regressions`, `products-db-regressions`; cleanup PASSED |
| `a6abed87854c7c9580d3e86a7652fd39ea2b6419` | full | 20/21 | FAILED: `auth-initialization`, with an observed `auth.docker.io` DNS/image-metadata error recorded for that attempt; cleanup PASSED |
| Preparation attempt at the 2026-11-02 candidate root (`1860d22b...`) | not executed | 0 suites | Outer exit 1; no suite ran. Overlapped a concurrent run at `a6abed87...` during cache preparation; own cleanup PASSED |

These three outcomes stay failed/incomplete exactly as recorded; they are not
superseded by the passing runs in [§3](#3-local-acceptance-and-independent-reproduction). The
`auth.docker.io` DNS observation explains nothing about the `cc359337`
PostgreSQL-backed failures or any historical portal failure — it is recorded
only for the attempt where it was observed. TDD RED/GREEN logs in the same
evidence path keep their real scope: some initial RED cases were missing-API
errors, and later review cases are explicit behavioral regressions; no
retroactive RED or coverage measurement is introduced by this record.

## 9. Method decision

Whether two independently executed, version-locked local runs are an accepted
equivalent to the authenticated private-integration workflow for the full-composition validation gate of HU-INF-02 was presented as an explicit methodology choice. On 2026-11-02 the project user coordinating this acceptance **adopted Option B for this exact candidate**, confirming: “Sí, adoptar las dos corridas para esta aceptación.” The decision and retained limitations are recorded in `synkro-infra-postgres/docs/evidence/final-independent-2026-11-02/method-adoption.md`.

| | Option A — authenticated private workflow | Option B — version-locked isolated local + independent reproduction |
|---|---|---|
| What it is | Dispatch `.github/workflows/private-integration.yml` with approved private-dependency read access on its hosted runner | What [§3](#3-local-acceptance-and-independent-reproduction) already did: two operators, two isolated local environments, same pinned root/tree/lock, hash-checked evidence exchange |
| Strength | Exercises the real CI/CD path this project will eventually depend on | Achievable now without provisioning; gives independent-operator confirmation of an exact, auditable object (root/tree/lock), not just a report |
| Limitation | Requires approved dependency access and an actual successful workflow run; neither is established by these local records | Does not exercise Actions/private integration, does not prove persistent qa/main provisioning, reuses caches (not a cold build), and relies on the recorded hash/lock and identity checks in [§2](#2-verified-candidate-identity)–[§3](#3-local-acceptance-and-independent-reproduction) |

**Proposed dominant criterion:** exact, independently reproducible object
identity (same root, same tree, same lock, checked by two separate operators)
outweighs running on the real CI substrate for this specific acceptance
round, while retaining the limitation that the authenticated workflow itself was not exercised by these runs.

**Accepted cost / limitations of adopted Option B:** private CI/QA
provisioning stays unproven; caches are reused, not cold; no SLA/RTO is
measured; no product feature is included or implied by this acceptance; the
host before/after comparison stays a reported-and-confirmed fact, not an
independently reproduced one (§5, §7).

**Consequences:** the two-run method is adopted for this exact candidate;
publication follows the [scoped delivery authorization](delivery-authorization-and-release-2026-11-02.md).
Required evidence, peer review and actual release/closure records remain
independently attributable.

**Responsible for adoption:** the project user coordinating HU-INF-02 acceptance, explicitly confirmed in this working session on 2026-11-02. This decision satisfies the method-selection gate for this candidate; Jordan's report confirmation and actual PR approvals remain separate. Existing CI outcomes and protected-branch requirements are unchanged.

## 10. Published review artifacts

These PRs published the prepared changes for review. All seven merged on
2026-11-02, in the order recorded below; see
[§11](#11-post-merge-reconciliation-2026-11-02) for the merge evidence,
review gaps and remaining gates. Their reviewed heads are recorded below
and remain the basis for the tree-equality checks in [§6](#6-current-cross-component-state-as-reported);
the separate method decision is recorded in §9.

| Repository / PR | Base | Reviewed head | Scope |
|---|---|---|---|
| `synkro-worker` PR #23 | `main` | `78c471b91eeea9037f599a360934d47bfccd3ac8` | Reviewed QA implementation promotion slice |
| `synkro-worker` PR #24 | `release/worker-run-loops-to-main` (retargeted to `main` before merge) | `5c3e18d2b48379b5539b45ec304aebc7ba321cd8` | Reviewed QA implementation promotion slice |
| `synkro-worker` PR #25 | `release/worker-http-transport-to-main` (retargeted to `main` before merge) | `5dcd47fb210a9ea9dc8d635683d9def86e847b0a` | Reviewed QA implementation promotion slice |
| `synkro-worker` PR #26 | `release/worker-products-adapter-to-main` (retargeted to `main` before merge) | `648f054e18b54a2a824747185f2ad2512b493c38` | Reviewed QA implementation promotion slice |
| `synkro-infra-postgres` PR #40 | `develop` | `eaa014cd083d603ee565e3b4dd5c2f89728b7f18` | Portal diagnostics, browser isolation and attributed evidence |
| `synkro-infra-postgres` PR #41 | `qa` | `4522a3e8dd49078bf8849d85d919ed9f64476bac` | Portal diagnostics, browser isolation and attributed evidence |
| `synkro-infra-postgres` PR #42 | `main` | `e5403880b3a84f9d2d5b68b34177c814a8f84727` | Portal diagnostics, browser isolation and attributed evidence |

Infra review heads share tree `798c0e188a4cd222713dbddaeb44575e91f2107b`. Compared with executed root `1860d22ba026a1ccb67cf5dfa02bfcbc5db5b593`, their only changes are the new evidence catalog files; all pre-existing source/configuration/lock blobs are identical. The complete acceptances retain root `1860d22b...` as the executed/tested object, rather than claiming these publication commits were executed by the 21/21 runs in §3. Historical exports retain their original bytes, line endings and hashes; whitespace checks apply to implementation and newly authored prose.

Worker PRs #23–#26 were an ordered review stack: #23 targeted `main` directly; #24–#26 originally targeted the preceding review branch and had `main` as their final merge destination. The merges occurred in order; this audit does not establish the exact timing or cause of each base-change/review-dismissal event. All four cuts passed their own unit, vet and build checks; final head `648f054e18b54a2a824747185f2ad2512b493c38` has the exact QA/selected-owner tree `16b31e7815b1b91fc932a02273921873ff031f27`. No new real-service or race run is claimed for those publication SHAs.

<a id="11-post-merge-reconciliation-2026-11-02"></a>

## 11. Post-merge reconciliation — 2026-11-02

**Authoritative source:** read-only GitHub PR/ref inspection and local Git
object comparison, recorded in structured form in
[`15-project-control/evidence/infra-merges-2026-11-02.json`](evidence/infra-merges-2026-11-02.json)
(observed `2026-11-02T21:12:44Z`). That file is retained as evidence and is
not edited by this reconciliation; this section summarizes it and does not
duplicate its full review payload.

### Merges and final destinations

| Repository / PR | Destination | Merge commit | Order respected |
|---|---|---|---|
| `synkro-worker` #23 | `main` | `15d4a89d6b16c080f3a5834ab1e8bfba294ee87f` | Yes — first |
| `synkro-worker` #24 | `main` (retargeted) | `2595e6b32945f26260f24037565ea8baefc8267b` | Yes — second |
| `synkro-worker` #25 | `main` (retargeted) | `3d61ea10ab2a4cd47ff45bc88aa8f7ef2855c601` | Yes — third |
| `synkro-worker` #26 | `main` (retargeted) | `799c8250c21da4446a0c1578a18fa30a397f1001` | Yes — fourth |
| `synkro-infra-postgres` #40 | `develop` | `6cc14c4c78274d8360c587b59ad57bc57da2dcf2` | Yes |
| `synkro-infra-postgres` #41 | `qa` | `d6b40425f4cdba4d92ae6e95ef4178edd34e6e74` | Yes |
| `synkro-infra-postgres` #42 | `main` | `fc40ed745db23b89734ee2f45201c2594a3c5839` | Yes |

All seven merges were performed by `AsolanoT`. Every merge-tree equals its
reviewed head's tree, and every reviewed head remains an ancestor of the
resulting branch — both checked directly against Git objects, not inferred
from the PR UI. The Worker and Infra tree-equality facts in
[§6](#6-current-cross-component-state-as-reported) are a direct consequence
of these seven merges, not a new test execution.

### Scoped delivery authorization

The project user explicitly directed publication without the professor approval
for this delivery on 2026-11-02. That approval is no longer a pending condition
for HU-INF-02. The [authorization and release record](delivery-authorization-and-release-2026-11-02.md)
defines the scope; general governance is unchanged. Historical raw review
observations above remain factual snapshots, not current blockers or fabricated
approvals. Jordan's current-content review is reconciled separately.

### Current state and next gates

- The Infra and Worker content changes described in [§2](#2-verified-candidate-identity)
  and the Worker PR scopes in [§10](#10-published-review-artifacts) are now on
  their respective permanent branches (table above); this does **not** mean a
  new `main` was executed or tested — the 21/21 independent result in
  [§3](#3-local-acceptance-and-independent-reproduction) remains attributed to
  candidate root `1860d22ba026a1ccb67cf5dfa02bfcbc5db5b593` only.
- The merged Worker source **implements** ADR-018's run-scoped key/response contract and the independent total-work-budget correction. That source fact does not establish every edge-case execution or automatically close HU-WRK-02/#265; the exact scope is recorded below.
- Annotated v2.0.0 tags and releases are now published for Infra and Worker at their verified main commits; see the [publication record](evidence/component-releases-2026-11-02.json). Original acceptance SHAs and owner pins are unchanged.
- This `synkro-docs` PR #290 itself carries a `JordanRG420` APPROVED review
  recorded against an earlier head (`ebaad7085ad187575902414486537899ce672395`),
  for the previous document; the content changes in this reconciliation
  postdate that review and require a fresh review before merge regardless.
- HU-INF-02/#239, HU-WRK-02/#265 and HU-DOCS-98/#266 remain open. Adopting
  Method B in [§9](#9-method-decision) on 2026-11-02 was not pending — it is
  the already-recorded decision basis for the 21/21 acceptance; it is
  distinct from, and does not substitute for, the PR review gaps above.

### Worker source and executed-contract scope

The [immutable-source inspection](evidence/worker-run-contract-2026-11-02.json)
checks the promoted main blobs against the selected Worker tree. The code
validates a run UUID before requests, freezes one opening intention per
product/run, counts a valid RESOLVED opening as pending reconciliation,
shares BatchSize across open/resolve quotas with fixed-width admission, and
contains a panic per job run. Cancellation remains cooperative. It is
incorrect to describe this source as the older daily-key placeholder.

The existing full-root suite `tests/worker_real_acceptance.py` at executed
root `1860d22b...` observed five steps: API fixture creation, Worker opening
and repeated single-OPEN reuse, Worker-driven resolution, actual process
restart followed by a distinct same-day alert, and old-key replay returning
only the first resolved alert. Both full runs reported 5/5 with real Auth,
Products and the Worker. The disposable override used BatchSize=1,
MaxPages=5 and a one-second schedule; it is not a pagination/load or
all-batch-sizes certification.

The selected owner's `docs/handoff/HU-WRK-02-run-contract.md` and its
versioned evidence keep their own earlier controlled, race-enabled Linux
and fixture-scoped real-Products execution identities. Controlled
lost-response/frozen-intention/invalid-identity/RESOLVED-200-or-201 cases do
not become new real-root executions here. In particular the concurrent
creation/read race and all failure/pagination permutations were not forced
by the five-step root run. No durable run journal, fencing, hard timeout or
exactly-once episode guarantee is introduced.

The [checked Git reproduction route](evidence/infra-reproduction-route-2026-11-02.json) distinguishes cloning equivalent published source from importing the exact executed Git object. It is a new Git-only check, not a new full runtime execution.

## Correlations

- Release/component/promotion ledger → `10-devops/releases/2.0.0.md`
- Deployment topology and candidate composition → `05-architecture/deployment.md`
- Local setup / reproduction path → `10-devops/local-setup.md`
- E-INFRA executable evidence index → `11-quality/testing-strategy.md#e-infra`
- Root composition requirement → `04-requirements/traceability-matrix.md`
- HU-INF-02 and HU-DOCS-98 story records → `04-requirements/user-stories.md`
- Dated documentation-verification entries → `15-project-control/documentation-verification.md`
- Read-only post-merge evidence (PRs, reviews, refs, Git object checks) → `15-project-control/evidence/infra-merges-2026-11-02.json`


## 12. Final authorized publication and closure

This section supersedes the earlier preparation/open-gate states in this
dated record for HU-INF-02 only. The user authorized this delivery without
the professor approval, confirmed Jordan's final review, and instructed
release/publication and issue closure. The [scoped authorization](delivery-authorization-and-release-2026-11-02.md)
records that authority without inventing a GitHub approval. Annotated v2.0.0
Infra and Worker tags resolve to their actual verified main commits; exact
tag objects, source trees and release URLs are in the [release evidence](evidence/component-releases-2026-11-02.json).

The two original full runs remain 21/21 at root1860, lock unchanged. Sales
E2E-02 also passed its declared controlled fixture (Sales paused/resumed,
first response RUNNING, same-saga GET, one registration POST); it is not
spontaneous latency evidence. Earlier failed runs retain their own outcomes.
Publication of documentation PR #290 completes this scoped handoff and
closes HU-INF-02/#239; related Worker/DOCS/debt stories keep their own scope.
The board access limitation is recorded, not converted into a fictional
Project Status change.
