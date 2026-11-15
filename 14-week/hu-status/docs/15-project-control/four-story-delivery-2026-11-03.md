# Four-story delivery — 2026-11-03

## Actual delivery state

HU-INF-06/#291, HU-AUTH-15/#292 and HU-FE-09/#294 remain open. HU-AUTH-16/#293 was already closed by its owner after its develop PRs; that lifecycle fact does not establish a main release. Seven application QA PRs are merged. Infrastructure QA #44 is now merged. Five main PRs are merged; Sales #50 and Auth Portal #15/#16 remain open, so coordinated main delivery and the remaining formal closures are pending. See the dated post-merge audit below. Documentation PR #296 is updated last and remains unmerged.

| Repository | QA head / immutable selected commit | PR | State |
|---|---|---|---|
| synkro-auth-api | `c9c1410e4c32aebbbdf01cd546835c221e76fe02` | [#39](https://github.com/code-corhuila/synkro-auth-api/pull/39) | Merged by scoped owner authorization |
| synkro-sales-portal | `d948f71534418a5096693619bff76ce8f85669b9` | [#47](https://github.com/code-corhuila/synkro-sales-portal/pull/47) | Merged by scoped owner authorization |
| synkro-sales-portal | `5da98e5d936b7a6a366164cd786c4efcc9ec6884` | [#48](https://github.com/code-corhuila/synkro-sales-portal/pull/48) | Merged by scoped owner authorization |
| synkro-front | `2b3b39a5b378bb4b9573fabd7abac528c36d2149` | [#45](https://github.com/code-corhuila/synkro-front/pull/45) | Merged by scoped owner authorization |
| synkro-auth-portal | `23f0ff79043a58faa0e5eaaf64a2aecf4f0f7e40` | [#11](https://github.com/code-corhuila/synkro-auth-portal/pull/11) | Merged by scoped owner authorization |
| synkro-auth-portal | `234b2955c20938dfdb016201407777f94b75bf53` | [#12](https://github.com/code-corhuila/synkro-auth-portal/pull/12) | Merged by scoped owner authorization |
| synkro-auth-portal | `42f569e22ffc7f85e8917874a0fdbcf27bc2b6ee` | [#13](https://github.com/code-corhuila/synkro-auth-portal/pull/13) | Merged by scoped owner authorization |
| synkro-infra-postgres | `c0b3a15517cf5e35082ffed47b4140e206dc15ce` | [#44](https://github.com/code-corhuila/synkro-infra-postgres/pull/44) | Merged; confirmed in the 2026-11-04 audit |

The [branch verification](evidence/four-story-2026-11-03/qa-branches.json) proves that the four final application QA trees equal their reviewed develop trees and records distinct merge commits. Every promoted leaf retains `cherry-pick -x` provenance. Sales merged before the Host; Auth contracts, creation and screen merged in order. [Publication and scoped decision](evidence/four-story-2026-11-03/publication.json) distinguishes the owner's QA review exception from an actual teammate/CODEOWNERS approval. It is not an exception for main. Checked failed hosted jobs did not start because of account billing; their failure status is retained rather than called green.

Infrastructure QA #44 merged with its exact application pins. Its tested candidate remains identified separately from the merge commit. This does not establish a provisioned private staging environment or production deployment.

Eight separate main proposals target main and preserve QA cherry-pick provenance. Five are now merged, two are ready for review and the final Auth Portal slice remains Draft pending its predecessor. The [source comparison](evidence/four-story-2026-11-03/source-equivalence.json) proves that the four final application trees equal the QA-tested trees. The Infra proposal differs from the executed QA root only in its active lock and selection note, pinning equivalent immutable release candidates. Its [unit/configuration check](evidence/four-story-2026-11-03/main-infra-unit.json) passed; no new full main execution is claimed. For the remaining main PRs, predecessor integration, main teammate review and applicable ariel5253 approval remain required. Observed merges are not retrospectively labelled as approvals. The QA review exception is not extended.

| Repository | Main candidate | PR | State |
|---|---|---|---|
| synkro-auth-api | `9f34dc79b2d7134adc943b963de831e3f4623574` | [#40](https://github.com/code-corhuila/synkro-auth-api/pull/40) | Merged; exact candidate tree retained |
| synkro-sales-portal | `ce10f829c2c274dbcf2399fd1a61458d4804771f` | [#49](https://github.com/code-corhuila/synkro-sales-portal/pull/49) | Merged; exact candidate tree retained |
| synkro-sales-portal | `7c08f4430168adda9a882b9970049559a0b44155` | [#50](https://github.com/code-corhuila/synkro-sales-portal/pull/50) | Open; ready for required reviews |
| synkro-front | `84f3d894e7c7030f441227aab89ac1abd76fa49a` | [#46](https://github.com/code-corhuila/synkro-front/pull/46) | Merged; exact candidate tree retained |
| synkro-auth-portal | `c2f62cf01a3619159a8e839ae0501a726bedbce4` | [#14](https://github.com/code-corhuila/synkro-auth-portal/pull/14) | Merged; exact candidate tree retained |
| synkro-auth-portal | `5d5fd0c65cccc0f6f94982f88ee645aac00ddc1d` | [#15](https://github.com/code-corhuila/synkro-auth-portal/pull/15) | Open; ready for required reviews |
| synkro-auth-portal | `a953f22e64b8faf0acdfeaba20d5d1451e842740` | [#16](https://github.com/code-corhuila/synkro-auth-portal/pull/16) | Draft; merge #15 first |
| synkro-infra-postgres | `a60fb579f692eba75a06f7231dc6fa80be938b1c` | [#45](https://github.com/code-corhuila/synkro-infra-postgres/pull/45) | Merged; exact candidate tree retained |

## Exact QA execution

Full product verifier root: `c0b3a15517cf5e35082ffed47b4140e206dc15ce`. Lock SHA-256: `b742a6e593b47cbec9a995220274e83ea8b8f9d928040e9963b9fee097f85da5`. [All eighteen snapshots](evidence/four-story-2026-11-03/selection.json) include the compatible unchanged owner pins and the exact Sales DB release required by Mongo recovery. They are not described as all eighteen current QA heads.

The unchanged full plan passed **21/21**, with inner/outer exit 0, validated export and cleanup. Its [Sales browser result](evidence/four-story-2026-11-03/full/sales-registration-browser-result.json) records seven passing scenarios, including E2E-02 under the explicitly controlled Sales-pause/1 ms Workflow-response fixture; this is not a spontaneous RUNNING claim. See the [manifest](evidence/four-story-2026-11-03/full/manifest.json), [outer record](evidence/four-story-2026-11-03/full/isolated-run.json) and [report](evidence/four-story-2026-11-03/full/report.md). Historical INF-06 main/develop runs and retained failures stay in the [prior catalog](current-branch-sales-verification-2026-11-02.md); they are not renamed as this run.

The separate combined check used private harness root `18502f34070b0468dd563872ac8bbf09a24c7988` with the **same lock**. Its sole selected child passed with exit 0; available-scope inner/outer exit 2 explicitly means supplementary scope. Export and both cleanup layers passed. The [result](evidence/four-story-2026-11-03/integrated/qa-integrated-result.json) records 14 report checks, 14 user-browser checks, 3 recovery checks and 8 sale-persistence checks.

Report comparisons use the real Host/Gateway/Workflow/Sales API for ADMIN and an owning SALESPERSON: daily, monthly, top products, integer totals, UTC filters, empty states and INVENTORY denial. User checks use real registration/login/lookup through Gateway/Auth/PostgreSQL, duplicate email, same-key/body replay after a committed response is deliberately lost, non-ADMIN rejection and 401 session cleanup. The missing-credential 401 is controlled, not natural JWT expiry. Auth remote recovery uses a controlled browser transport interruption followed by real remote loading, not a fabricated service response or a stopped container. Persistence checks preserve frozen totals after a public product-price change and an owned Sales API restart, with no second stock deduction.

Desktop 1440×900 and narrow 375-pixel layouts, keyboard order/focus and actual Host spacing were checked. [Desktop](evidence/four-story-2026-11-03/users_desktop.png) and [narrow](evidence/four-story-2026-11-03/users_narrow.png) captures contain disposable synthetic accounts. The product remains a desktop web application with an adaptive layout.

## Local checks and prior component evidence

Node 22.23.3: Sales 308 tests, 96.93% statements; Host 397 tests and 3 pre-existing TODOs, 95.73%; Auth portal 64 tests, 95.69%. Lint, TypeScript/build and compiled boundaries passed for all three. Infra discover passed 362 tests with 3 skips. [Operation results](evidence/four-story-2026-11-03/local-checks.json) retain their own scope.

AUTH-15's original [Auth PR #38](https://github.com/code-corhuila/synkro-auth-api/pull/38) records real PostgreSQL Maven core 189/adapters 122/app 218 (zero skipped), coverage gates and 52 real Gateway/Auth/DB checks. This QA integration does not claim to rerun that entire owner fixture. It adds no backend production, migration or contract change. FE-09 develop PRs Sales #44/#46 and Host #44 have Jordan's recorded approvals; the closed, unmerged Sales #45 is not called a successful promotion. AUTH-16 develop PRs #8/#9/#10 record AsolanoT APPROVED reviews before merging. The actual records, rather than PR existence alone, establish those review observations.

AUTH-16 tests were authored before implementation, but Claude's MCP could not execute the initial RED. That historical executed RED is not invented. Ten later behavioral regressions and the Host token regression were observed failing before their corrections and passing afterward. The method limit remains distinct from current successful runtime checks.

## Product and operational limits

Delivered on develop/application QA: ADMIN create and known-ID user lookup; role-based dashboard links and Sales summary; daily/monthly/top-products report screens; coherent login remote-recovery controls. Auth Service tokens still show their prior placeholder. User list-all/edit/delete/password recovery, user or inventory dashboard totals, profit analytics, persistent operational recovery, provisioned private CI/QA and production SLA/RTO are not added by these stories. Existing domain, schema, OpenAPI and Accepted ADRs remain unchanged.

The isolated runs used the declared cache sequentially. Owned fixtures were cleaned, all seventeen original synkro-dev container identities were retained and the heavy-work lease was released. No prune, original administrator reset, persistent platform shutdown or credential publication occurred. Temporary fixture passwords are retired and are not offered as working login credentials.

## Reproduction and completion route

Restore the [recorded owner selection](evidence/four-story-2026-11-03/selection.json) in clean sibling checkouts, then use the root's existing isolated runner with `--root-revision c0b3a15517cf5e35082ffed47b4140e206dc15ce --scope full` and a separately owned declared cache. Full execution remains distinct from supplements. For the combined run, the [harness bundle](evidence/four-story-2026-11-03/qa-harness.bundle) requires that product root and restores `18502f34070b0468dd563872ac8bbf09a24c7988`; run its isolated launcher with `--scope available --supplement qa-integrated`. [Driver sources](evidence/four-story-2026-11-03/reproduction/qa_integrated.py), the [extension identity](evidence/four-story-2026-11-03/extension-selection.json) and [hashes](evidence/four-story-2026-11-03/hashes.json) preserve the check; credentials/logs remain private.

Infra QA #44 is merged. Complete the remaining main proposals in order: Sales #50, Auth Portal #15, then #16. Infra main #45 was merged early and already pins their full candidates; it is not rolled back or silently relabelled as completed component promotion. Their source commits were reapplied with `cherry-pick -x`; no permanent branch was merged into another. Obtain applicable main approvals, merge and reconcile exact trees/locks before declaring coordinated main delivery or closing the three remaining HUs. Documentation #296 is deliberately not merged by this operation. No release version or new tag is invented.

## Post-merge audit — 2026-11-04

The [GitHub observation](evidence/four-story-2026-11-03/postmerge-2026-11-04.json) confirms Auth API #40, Sales #49, Host #46, Auth Portal #14 and Infra #45 merged to main with exactly their proposed trees. QA Infra #44 is also merged. Sales #50 and Auth Portal #15 are now ready for review; #16 remains Draft until #15 integrates. No missing review or approval is inferred from a merge.

Infra main pins the complete Sales/Auth portal candidates even though those final commits are not yet integrated into their main branches. Immutable pinned checkout remains distinct from checking out each current main branch. Complete #50 → #15 → #16 before declaring branch alignment or coordinated main delivery; no rollback, repin, new runtime run or HU closure was performed in this audit. The prior 21/21 plus 39 checks retain their original QA roots and limits. Docs #296 remains Draft and unmerged.
