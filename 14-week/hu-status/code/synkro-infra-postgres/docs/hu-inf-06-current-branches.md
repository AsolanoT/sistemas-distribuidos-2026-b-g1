# HU-INF-06 — Current-branch sales verification and operator review

Story: [HU-INF-06 #291](https://github.com/code-corhuila/synkro-docs/issues/291). Scope: local verification tooling for FR-005/006/007 and NFR-004/006/007/009. Domain models, migrations and public API contracts do not change. Local main verification is not a hosted production deployment.

## Source selection and attribution

Each execution records the published root baseline, effective root/tree, complete root delta, lock digest and seventeen owner commits. See [selection design](inf06-current-selection-design.md). The root delta includes the effective lock AND the historical-lock regression correction, its fixture and design; it is not a lock-only delta. The historical assertions remain against their explicit fixture, while the active lock has separate complete-owner and immutable-metadata checks.

The canonical full plan retains twenty-one suites and its original limits/assertions. Main effective root `6b6bec03755508abfd5293ddb72242933ff281a0` completed 21/21 with exit 0, export and cleanup PASSED. The all-current-develop-heads candidate has a recorded Mongo/Sales failure and remains a distinct execution. Mongo recovery requires Sales DB commit `344d917264bbb5ad17c40d2e3a33f217a7a94866`; an equal tree at another commit does not satisfy that identity check. A separately recorded compatible develop selection retains that exact dependency without relaxing the owner check. No prior failed run is relabelled.

The new supplementary tooling below has its own effective root and execution records. It does not retroactively alter canonical results. The working root dependency lock remains untouched; execution candidates supply their separately recorded locks.

## Persisted-sale supplement

`tests/inf06_sales_persistence.py` uses the existing `full_composition.execute(after_healthy=...)` extension and `OwnedServices`, not a second application orchestrator. It creates its own identities/customer/product through public APIs and registers only through Gateway → Workflow at `POST /api/v1/sagas/register-sale`.

The protocol checks one sale, frozen integer-cent total, one stock deduction, concrete sale identity in history, unchanged sale total after an ADMIN updates the product price through the existing public PUT contract, and unchanged detail/history after restarting only its owned Sales API. It checks ADMIN/owner access, other salesperson/INVENTORY rejection, missing/invalid credentials, unknown sale and replay without duplicate sale or stock deduction. It does not claim that a Sales API restart proves recovery of every interrupted saga. The existing seven real browser scenarios retain their separate assertions, including controlled failure/compensation.

The public supplement result contains fixed checks/categories and safe ownership/revision facts. Owner free text, private login values, JWTs, raw diagnostics and screenshots are not exported. The supplementary fixture cleans up through the existing ownership guards and finally blocks.

## Explicit operator review

`tests/inf06_review.py` creates a fresh owned fixture through the same mechanism. The existing approved initialization CLI creates its initial ADMIN; no shared administrator is reset. A real login is checked, an owner-only private login file is written inside the private fixture directory, and a credential-free READY marker is created. The helper waits for its own STOP file or its bounded six-hour lifetime, then normal cleanup runs. A review session is not a full acceptance.

The Gateway's pinned NGINX configuration accepts ONE literal CORS origin. Review therefore selects its validated external loopback origin; normal automated fixtures retain `http://localhost:5173`. Comma-separated origins are not supported. Ports outside 1–65535, non-loopback hosts, userinfo, paths and unsupported schemes are rejected before fixture creation. Host-side transfer must restrict the receiving directory before copying credentials and must verify login through the actual external URL. Credentials must not be delivered for a fixture already cleaned up.

## Supplement launch and evidence

See [launch design](inf06-supplement-launch.md). Explicit `--supplement sales-persistence`, `review-main` or `review-develop` requires scope `available` and cannot combine with `--suite`. The default full plan still contains twenty-one suites. Only review modes publish fixed loopback frontend/Gateway ports; the Docker daemon/socket is never published. The result exporter uses a fixed filename allowlist and never copies the private access file.

## Executed tests and limits

Codex executed full discovery of the reviewed tooling: **362 tests, OK, two skipped**, in 85.829 seconds using the short Windows temporary parent. The earlier deep-temporary attempt failed and remains recorded; no assertions were removed to obtain the passing result. Dedicated launch/export tests, observed CORS regression outputs and the initial draft's two test errors also remain in the private execution package.

Claude authored tests and changes but could not execute Python through its non-interactive MCP. Its static review is not RED/GREEN evidence. A separate reconstructed-prior-algorithm comparison confirmed that the concrete-history and frozen-price regressions fail against the earlier count-only/no-price-change checks; this is a counterexample executed later, not a claim of historical TDD execution. No real Docker persistence result or live reviewer handoff is claimed by these unit tests.

## Real execution record

Main canonical root `6b6bec03755508abfd5293ddb72242933ff281a0` and compatible develop root `557454f5f46371a91a274b1cb07e84cf0453b09f` separately completed 21/21 with exit 0, validated export and cleanup. The original all-develop-heads run remains 18/21; its failures are not relabelled.

Real persistence supplements on main tooling root `31ddb731679a52fca52dacda043e571e29d14665` and compatible develop tooling root `5dd8098adb3684ebf35a543ba5c63ff42d48083b` each passed the eight fixed checks, with a stored total of 8642 cents and one stock deduction. The available-scope verifier retains exit 2; each supplemental child exited 0, and export/cleanup passed. This is supplementary evidence, not another 21/21 result.

The separate main operator fixture was handed off with real external-URL login verified, private Windows ACL verified and a read-only ownership check of its STOP mechanism. Its source root is the same main tooling root. The fixture remains explicitly live until its own STOP or bounded timeout; it is not described as already cleaned. The receiving host controller was corrected to follow the verifier's owned `sk-*` temporary parent, with an observed path regression before the correction. Application sources, assertions and timeouts were not changed by that handoff correction.

Deployment, testing and requirement links are prepared in the companion documentation working copy. Independent team review, relevant CI, publication and normal repository approvals remain separate. No earlier delivery-specific approval exception is extended, and this document does not close the story. Source bundles restore the exact private verification candidates; they are not instructions to promote their effective locks into permanent branches without review.
