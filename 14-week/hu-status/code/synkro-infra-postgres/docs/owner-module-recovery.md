# Owner module preparation and Mongo/Sales diagnostics

This recovery belongs to HU-INF-02 (#239), supporting NFR-004, NFR-006,
NFR-007 and NFR-009. Domain rules, migrations and public API contracts do not change.

## Sales API selection

The dependency lock selects the explicit Sales API release-branch candidate
`c355ce0742163af3563054ab6caa9985ae7599db` by its head commit. It applies only the
module preparation correction and its regressions/design note on top of the
previous v2.0.0 delivery. The existing root deployment override remains required.

Sales API PR #32 (head `c355ce0742163af3563054ab6caa9985ae7599db`) has since been
merged into `main` at commit `80e10b3578992f94cf696c1d079b424888fee6da`. The pin
above intentionally stays on the PR's head commit rather than moving to the merge
commit: the dependency-lock and protected-files guards verify against that exact
head revision, and repointing the pin would invalidate those guards without a
separate re-verification pass. Publication of this candidate as a new tagged
release has not been checked and is not asserted here.

The lock entry's `status` text records the state when this selection was prepared;
its pending-review and pending-merge wording is historical metadata. The subsequent
merge is recorded above. The lock bytes are retained for reproducible selection
and do not serve as a current approval or release-status record.

The owner launcher prepares and verifies a fresh, labelled module cache before
creating database resources. Integration uses the same cache with module downloads
disabled while retaining its Mongo network. The 34 real scenarios, race detection,
coverage gate and Sales DB revision remain unchanged.

## Mongo/Sales phase evidence

Phase markers describe fixed checkpoints of the existing suite. The local verifier
may include only recognised phase names in a failed suite's public reason. It must
not publish child output, credentials or arbitrary diagnostic text. A marker never
changes a nonzero exit into success and does not prove the cause of a failure.

Startup, initial verification, step-down, negative readiness and recovery readiness
must remain distinguishable without changing their existing assertions or limits.
The intermittency reported on another machine remains unresolved until a failing
phase and its cause are observed; a local successful run alone does not explain it.

## Portal-delivery phase evidence

HU-INF-02 extends the same fixed-checkpoint design to the `portal-delivery` suite,
supporting NFR-004, NFR-006, NFR-007 and NFR-009. The suite still builds, composes
and probes the real sibling portals; this change adds only an observability layer
around its existing assertions and does not alter them or their timeouts.

A closed Python enum (`tests/fixtures/portal_delivery_phase.py`) names nine fixed
checkpoints: `prepare`, `network-create`, `config`, `build-test`, `up`, `http`,
`outage`, `standalone`, `cleanup`. `prepare` is the tracker's implicit starting
value, never entered explicitly, exactly like Mongo/Sales' own `prepare`. A tracker
rejects any name outside the enum and writes one
`SYNKRO-PORTAL-DELIVERY-PHASE`/`SYNKRO-PORTAL-DELIVERY-FAILURE` line per transition
to the suite's own stderr. The local runner (`scripts/verify_local.py`) reads only
these exact, fully-matched lines from `portal-delivery`'s private diagnostic file;
it never republishes child stdout/stderr, credentials or free text. A marker never
changes a nonzero exit into success, is never read from another suite's log, and
never substitutes for the suite's existing assertions.

The design mirrors the existing Mongo/Sales phase markers above: a closed enum
duplicated once in the runner for a cross-check regression, a regex matched with
`fullmatch` so forged or partial lines are ignored, and a `failed in phase X` /
`last entered phase X` reason appended only when the failing or last-run suite is
`portal-delivery` itself. The difference is language (a Python tracker instead of
the Node one, since the suite itself is Python) and that `cleanup` is tracked as
its own checkpoint: the suite marks its failure inside its own `except` clause,
before its `finally` cleanup runs, so a later cleanup failure is attributed to
`cleanup` and an earlier build/up/outage failure keeps its own phase instead of
being overwritten by cleanup entering its own checkpoint afterwards.

The existing disposable network is still created before any `try`; this change does
not move that call inside a try/finally. If creation itself fails, no network
removal is attempted and the original error is not replaced by a cleanup error.
Cleanup stays scoped to the resources this suite itself owns (its disposable
network and its own compose project's containers, checked against existing
ownership labels); it is not widened to inspect or remove anything else.

Jordan's independent reproduction reported `FAILED 20/21` with `portal-delivery`
exiting 1 after about 1.6 seconds at commit `f60e2795`, cause not observed locally.
Two later external diagnostic runs (a targeted run and a full `21/21` run) reported
PASS. This change does not identify or claim to fix that cause. It adds a phase
marker so a future failure of `portal-delivery` names the checkpoint it failed in
(for example, before `config` even runs vs. during `up` or `outage`), instead of
only the generic suppressed-diagnostics reason.

| NFR | How this change applies |
|---|---|
| NFR-004 | The public reason stays built only from a closed enum and trusted exit/timeout facts; no child stdout/stderr, path or credential is published. |
| NFR-006 | A nonzero exit or timeout is still reported as failure; the phase note is additive context and never flips `status`. |
| NFR-007 | Cleanup ownership verification and the disposable network's create-before-`try` placement are unchanged; `cleanup` is tracked as a phase without widening what cleanup inspects or removes. |
| NFR-009 | The failing or last-entered checkpoint is visible per run without exposing raw diagnostics, closing for `portal-delivery` the same traceability gap already closed for Mongo/Sales above. |

No domain entity, migration, public API contract or business rule changes with this
delivery: the change is confined to local verification tooling
(`scripts/verify_local.py`, `tests/fixtures/portal_delivery_phase.py` and the
`portal-delivery` suite's own instrumentation) and its regressions.

## Customers Portal evidence snapshot isolation and failure capture

HU-INF-02, supporting NFR-004, NFR-006, NFR-007 and NFR-009. This is local
verification tooling only: no domain rule, migration, public contract, dependency pin,
image, assertion or deadline changes.

### Observed defect (reproduced in a disposable Git fixture)

The owner's `scripts/acceptance.mjs` (read from the pinned `synkro-customers-portal`
revision with `git show`, not from its current HEAD) writes `evidence/failure.png` only
when the run fails. That path is neither tracked nor ignored (`.gitignore` excludes only
`evidence/raw/`). `read_owner_result()` restored tracked evidence with
`git checkout -- evidence`, which does not remove a new untracked file, so after a failing
run the snapshot is left with `?? evidence/failure.png` and the next
`verify_snapshot()` rejects it. The fixture regression reproduces exactly this.

What is established: the residue defect, and that a dirty snapshot makes
`verify_snapshot()` raise `Invalid`. What is **not** established: that this residue was
the cause of the earlier near-immediate `sales-registration-browser` failure. That run
exported no traceback, so the link is a hypothesis until the targeted
Customers → Sales diagnostic shows the concrete error. Likewise the original
`customers-real-browser` failure (last recorded check `customersWarmOutage`, no
`browserPortalRecovery`) has no captured cause; it is not attributed to the portal UI,
DNS, permissions or the host.

A second gap: `read_owner_result()` ran only after both `npm ci` and `node` returned. If
`npm ci` raised `CalledProcessError` (`check=True`) or the browser run raised
`TimeoutExpired`, no restore happened at all.

### Design

1. **Baseline before the owner runs.** `owner_evidence_baseline()` records, without
   following links, whether each known capture already exists and a fingerprint
   (modification time and SHA-256) of the owner's tracked result file.
2. **Restore always runs, and the first failure of any stage is the one reported.**
   `run_owner()` performs `npm ci` and the owner script; in its `finally` it reads the
   owner's result, restores tracked evidence, retires new known captures, and discards
   the private generated directory, in that order, each step protected from the failure
   of the previous one. The first failure wins: an exception from `npm ci`/Node, or, when
   those succeeded, a failed read/restore, is the exception that propagates and its
   stage (`npm-ci`, `browser-run`, `result-read`) is the reported stage. `result-read` is
   marked only when nothing failed before, and `cleanup` only when nothing failed before
   it, so later progress never overwrites the stage that failed. A later failure of the
   restore or of the discard never replaces the first one; each is recorded as a closed
   secondary name (`restore-failed`, `discard-failed`) and nothing else. `cleanup` is the
   principal failure only when no earlier stage failed.
3. **Retire only attributable captures.** The only known capture is the closed set
   `{evidence/failure.png}`. It is removed only when all of these hold: it did not exist
   in the baseline; it is a regular file, not a link, and `evidence/` is not a link;
   `git status --porcelain` for exactly that path reports it as untracked (so tracked and
   ignored files are never removed); then a single `unlink` of that one path. There is
   no `git clean`, no `-x`, no directory removal, and no widening to other names. Files
   that pre-existed, belong to someone else, are ignored (`evidence/raw/`), tracked,
   links, or historical data are left exactly as found. If a foreign untracked file
   remains, the next `verify_snapshot()` still rejects the snapshot, which is the
   intended signal.
4. **Never republish a stale result.** The owner result counts as produced by this
   attempt only if the file exists and its fingerprint differs from the baseline. A
   missing, unreadable, invalid, non-object or unchanged file yields "not produced": the
   public result then records `status` `NOT PRODUCED`, a closed `stage` (`prepare`,
   `npm-ci`, `browser-run`, `result-read`, `cleanup`), a closed `category` and, when
   present, the closed `secondary` names above; never the old tracked content.
5. **Closed failure capture.** On an owner `FAIL` the public
   `customers-browser-result.json` gains `failure` with exactly two keys: a closed
   `category` (`expectation-timeout`, `locator-timeout`, `assertion`, `docker-command`,
   `network`, `browser-closed`, `unclassified`) and `targets`, a list of closed names
   (`module-unavailable-message`, `retry-module-button`, `customers-heading`) chosen by
   matching the owner's own fixed UI strings against the reason. The matched text is never
   copied. No excerpt of the owner's text is published: a character allowlist, a short
   length and a keyword blacklist cannot make arbitrary text safe (a short code or a name
   passes all three), so none of them is relied on. The free-text `reason`, raw logs and
   `failure.png` are never published. The owner keeps its own `evidence/raw/` (ignored)
   untouched.

### Traceability

| NFR | How this change applies |
|---|---|
| NFR-004 | Public output is built only from closed categories, closed target names, closed stages and closed secondary names; no part of the owner's text, `reason`, raw log, capture or credential is published. Regressions assert this for short, harmless-looking values and for a secret sentinel. |
| NFR-006 | The owner's `FAIL`/exit status is unchanged and never turned into success; a result the attempt did not produce is never reported as its result. |
| NFR-007 | Cleanup is scoped to one known file attributable to this attempt, with ownership checks before removal; nothing else in the snapshot, no ignored data and no sibling repository is touched. |
| NFR-009 | The failing stage and category are visible per run, and `sales-registration-browser` is no longer blocked by a leftover from the previous suite, so each suite produces its own evidence. |

## Snapshot bytes and verification scope

New disposable snapshots disable automatic CRLF conversion in their local Git
configuration before checkout. Repository attributes remain authoritative. Original
repositories, global Git settings and historical evidence are not rewritten.

Run the owner's fixture regressions first, then the real owner integration and the
separate `mongo-sales` suite using the exact committed root and dependency lock.
A fresh full execution is distinct from a targeted run. Verification on the author's
machine is distinct from Jordan's independent reproduction, which requires his own
record and confirmation. Any later dependency revision changes the verification
selection and must be recorded explicitly.
