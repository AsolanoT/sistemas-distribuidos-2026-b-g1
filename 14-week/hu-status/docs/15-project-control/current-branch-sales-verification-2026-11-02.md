# HU-INF-06 — Current-branch sales verification

Status: in progress. This record is not approval, a release, a completed acceptance or a hosted production deployment. Story: [HU-INF-06 #291](https://github.com/code-corhuila/synkro-docs/issues/291).

Implementation proposed in [Infra PR #43](https://github.com/code-corhuila/synkro-infra-postgres/pull/43), commit `14b95d7f0f6439a8622727fa2e60100f8562a0f0`, towards develop. Publication does not replace the exact execution identities below or establish CI/peer approval. The changed code/test bytes match the executed tooling candidates; documentation and the default delivery lock remain separately identifiable.

## Frozen selections

Remote refs were captured at 2026-11-03 00:17 UTC (2026-11-02 in Colombia). At that observation, the eighteen code repositories had equal main/qa/develop trees, with separately identified commits. This observation does not include subsequent AUTH-15 or FE-09 worktree changes.

| Selection | Published root baseline | Effective verification root | Effective lock SHA-256 |
|---|---|---|---|
| main | `fc40ed745db23b89734ee2f45201c2594a3c5839` | `6b6bec03755508abfd5293ddb72242933ff281a0` | `7bd6985a0c7a0242fb90e8104ca3171d1b40ed38f861a2ac527dd2582c48f1f2` |
| develop | `6cc14c4c78274d8360c587b59ad57bc57da2dcf2` | `dc7ef8b7c44bc68a665af5d2a43ba6ca1fe4e48a` | `c1aa77963b96efa66b7be3f3d47036ac5092ae075f008c5f98ffd9998c7f324e` |
| develop, compatible dependency selection | `6cc14c4c78274d8360c587b59ad57bc57da2dcf2` | `557454f5f46371a91a274b1cb07e84cf0453b09f` | `5307cac9e9248da2b1d5c28b0543e3d56f83f7947208060f74de0e661b215940` |

The effective roots select all seventeen current owner revisions. They also include the historical-lock regression correction and its design/fixture. They are derived verification candidates, not executions of an unmodified published root. The old exact-pin assertions remain against an explicit historical fixture; active locks are checked separately, including annotated-tag semantics. Full unit discovery passed 308 tests per selection with two skips before Docker acceptance.

## Preparation failures retained

The [first main attempt](evidence/hu-inf-06-2026-11-02/preparation-attempt-1/isolated-run.json) failed during a Windows snapshot-directory rename before Docker started; its precise cause remains unestablished. A [second attempt](evidence/hu-inf-06-2026-11-02/preparation-attempt-2/isolated-run.json) failed when Python packaged a source path longer than 260 characters. An [independent file probe](evidence/hu-inf-06-2026-11-02/windows-path-limit-probe.json) reproduced ordinary access failing with WinError 3 at 273 characters while extended-path access succeeded. Using the default user temporary parent brings the longest final source-file path in these selections to 250 characters. Git's staging uses its existing long-path handling. Both failed attempts retain exit 1 and successful outer cleanup; neither counts as an executed acceptance suite.

## Execution and remaining checks

The all-current-develop-heads candidate completed **18/21**, exit 1, with export and outer cleanup PASSED, in 1370.4 seconds. Failed suites: `mongo-sales`, `mongo-owner-sales`, `sales-runtime`. The captured private diagnostics confirmed the exact Sales DB checkout rejection in Mongo/Sales (phase `root-sales-recovery-dispatch`) and Sales runtime. The owner's recovery and integration contract requires commit `344d917264bbb5ad17c40d2e3a33f217a7a94866`; the selected develop DB HEAD was `9cfbde7db4bea7bacad70370c60f91f8eb917c04`. Equal trees do not satisfy the owner's commit-identity check. The compatible selection records this one explicit dependency exception and preserves all other frozen develop owners. Its full run is separate; the 18/21 result is not changed or reused as a passing result. Host tag verification and ten selection tests passed for the compatible candidate before launch.

The reviewed supplemental tooling passed **362 unit tests with two skips** in 85.829 seconds on Windows with the short temporary parent. Its private immutable execution candidates are main `31ddb731679a52fca52dacda043e571e29d14665` and compatible develop `5dd8098adb3684ebf35a543ba5c63ff42d48083b`. Claude could edit but could not execute Python through its MCP; Codex executed these unit checks. The count-only-history and price-change comparison against a reconstructed prior algorithm is a later counterexample, not a claimed historical RED/GREEN run.

The main candidate `6b6bec03755508abfd5293ddb72242933ff281a0` completed **21/21 PASSED**, inner/outer exit 0, with export and outer cleanup PASSED. Its outer execution is `run-429dd4035662426595136729825e9f06`; elapsed time including cache preparation was 3082.9 seconds. The [manifest](evidence/hu-inf-06-2026-11-02/main/manifest.json) and [outer execution record](evidence/hu-inf-06-2026-11-02/main/isolated-run.json) preserve the exact selection and outcomes.

The compatible develop candidate `557454f5f46371a91a274b1cb07e84cf0453b09f` separately completed **21/21 PASSED**, inner/outer exit 0, validated export and outer cleanup PASSED, in 1635.3 seconds. Its [manifest](evidence/hu-inf-06-2026-11-02/develop-compatible/manifest.json) and [outer execution record](evidence/hu-inf-06-2026-11-02/develop-compatible/isolated-run.json) retain their own root and effective lock. All three previously failing suites passed. Neither full-run result establishes the later supplementary restart check or a live operator handoff.

The canonical full runs execute sequentially in a labelled, isolated daemon with an explicitly declared INF-06 cache. The normal plan remains twenty-one suites. Disposable acceptance cleanup is distinct from a later, explicitly handed-off review fixture. No existing synkro-dev service, data volume or administrator is eligible for removal or reset.

[Recorded invocations](evidence/hu-inf-06-2026-11-02/commands.json) retain each source selection, exact revision, scope, supplement/cache flags and outer timeout. Runtime directory/interpreter paths are represented by named source-restoration aliases; the literal Windows invocations remain private. Expected and actual effects are recorded below and in the per-run manifests/results. The final develop-based delivery working tree repeated all 362 unit tests successfully, with two skips, in 88.922 seconds; changed code/test bytes match both real supplemental execution candidates.

## Real persisted-sale results

Both real supplements passed all eight fixed checks: identities and data created through public APIs, registration through Gateway/Workflow, persisted total of **8642 cents**, one stock deduction, unchanged past-sale total after a later public product-price update, the concrete sale retained in history/detail after an owned Sales API restart, the ADMIN/owner/other salesperson/INVENTORY and 401/404 matrix, and same-intention replay without a duplicate sale or stock deduction. See [main result](evidence/hu-inf-06-2026-11-02/main-persistence/inf06-sales-persistence-result.json) and [compatible develop result](evidence/hu-inf-06-2026-11-02/develop-persistence/inf06-sales-persistence-result.json).

Each supplemental child exited 0. The available-scope verifier and outer runner retain **exit 2**, meaning partial scope, with the sole selected suite PASSED, validated export and inner/outer cleanup PASSED. These runs are not full acceptance or extra suites added to 21/21. The supplements restart only the owned Sales API; they do not claim a database restart after sale creation or recovery of every interrupted saga.

## Operator handoff and retained resources

At the [captured handoff](evidence/hu-inf-06-2026-11-02/operator-review-ready.json), the separate main review fixture was READY at `http://127.0.0.1:17773`, with Gateway on loopback port 18080. Login was verified through the actual frontend URL, including the configured origin response. Credentials were transferred privately, and both receiving directory and file ACLs were verified for the current Windows user only. The credential file is excluded from this report and package. The owned STOP procedure passed a read-only ownership check; no STOP was sent during verification.

The review fixture was ended through its guarded STOP on **2026-11-03 03:30:14 UTC (2026-11-02 22:30:14 Colombia)** to release the shared heavy-work lease before the separate FE-09 real API comparison. The review supplement, export and outer cleanup all passed; its private credential handoff file was retired. The captured URL is historical and no longer a live access offer. All seventeen pre-existing container identities/names/images were preserved. Only the two loopback HTTP ports had been published, and the declared cache ownership was verified. The final lifecycle record is [supplemental completion](evidence/hu-inf-06-2026-11-02/supplemental-completion.json); available-scope exit 2 remains distinct from full acceptance.

The host handoff controller initially searched outside the verifier's `sk-*` temporary parent. A live probe found zero matches for the old pattern and one for the actual nested path; the path regression was recorded before correction. The receiving Windows ACL check then used the native ACL tool without changing PowerShell execution policy. The existing fixture was retained, its owner ledger checked, and the real external login verified before handoff. Eight external controller tests passed separately from the 362 repository tests. No application source was patched in the running fixture.

The source package restores exact verification roots and seventeen clean owners from eighteen checked bundles; restoration and annotated-tag checks passed on a new independent local copy. This is source/package verification, not a second person's full execution. At this record's original cutoff, independent review, CI/publication and repository approvals were pending. Infra PR #43 subsequently merged into develop with Jordan's recorded approval. The [2026-11-03 catalog](four-story-delivery-2026-11-03.md) now records QA promotion, current gates and actual issue lifecycle; no old execution result is rewritten.

AUTH-15 and FE-09 are separate deliveries. The coordination report identified [Auth #38](https://github.com/code-corhuila/synkro-auth-api/pull/38); its author's report is not substituted for an independent review here. The FE-09 report received for coordination described simulated-gateway browser evidence and pending real API comparison/publication. This record does not assess later changes to either delivery; neither manual worktree is included in the frozen baseline above.

## Subsequent four-story integration

The [2026-11-03 delivery catalog](four-story-delivery-2026-11-03.md) supersedes the earlier coordination-only AUTH-15/FE-09 publication status and adds AUTH-16, exact QA results and remaining main gates. The historical handoff above ended through its owned STOP; it is not a current live credential offer.
