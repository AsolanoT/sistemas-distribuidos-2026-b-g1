# Current-branch verification selection

HU-INF-06 (#291) requires two immutable selections of the currently published main and develop owners. These are distinct from the earlier HU-INF-02 bill of materials. Each execution records the published root baseline, the derived root, its complete delta, the effective lock hash and all seventeen owner revisions. A local main selection is not a hosted production deployment.

## Observed test defect

The first discovery against the derived main lock ran 307 tests and failed three assertions in `test_final_composition_lock.py`: documentation revision, Products Portal candidate status and Worker candidate status. Those assertions encode the historical HU-INF-02 selection, rather than a contract that subsequent valid selections must retain. No Docker acceptance was started for that derived candidate. The failing output is preserved in the private execution record.

## Correction and checks

Keep the historical lock unchanged as an explicit test fixture and keep its exact-pin assertions. Label those tests as historical. Separately validate the active lock's complete owner set, immutable revisions, closed selection modes, tag metadata shape and candidate/tag separation. The existing runtime lock validator and annotated-tag verifier continue to check the active selection; a branch name or an equal tree must never be reported as an exact tagged commit.

The root lock is not rewritten by this correction. Main and develop effective locks are supplied by the execution selection, with each root delta recorded. Discovery must pass for both selections before either Docker acceptance begins. This change neither suppresses failures nor changes the twenty-one-suite plan, limits, browser assertions or cleanup ownership.

## Traceability

This selection correction supports NFR-006 (honest failure), NFR-007 (isolated sources) and NFR-009 (attributable evidence), and precedes the FR-005/FR-006/FR-007 real sales verification required by HU-INF-06.
