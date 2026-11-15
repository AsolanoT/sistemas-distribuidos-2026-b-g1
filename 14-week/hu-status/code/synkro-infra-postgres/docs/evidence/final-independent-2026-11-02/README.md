# HU-INF-02 — exact-candidate local and independent acceptance

Both executions below passed 21/21 using the product runner with scope full.
These are attributed candidate executions, not new executions of later
publication commits or proof of deployment to a persistent target environment.

| Item | Exact identity |
|---|---|
| Verified root | 1860d22ba026a1ccb67cf5dfa02bfcbc5db5b593 |
| Verified tree | 88fe440076d38b8191dfdb2e301e9a221bb6ca12 |
| Lock SHA-256 | 241eae7136c23f96c336959c39ffba184f16351bb768e873cc6beccaf5a56c28 |
| Local Codex outer / inner | run-6e4c20261f2c4dbf9e8961b8f51b88c0 / run-05ba884cf06745e5aa95b20d03cf6255 |
| Independent Jordan outer / inner | run-6b9245c272084dfe8b925bed1dece1b1 / run-7c54ae68f4b0425189fc6942ca9217f1 |

Each has all 21 suites passed, Worker 5/5, Sales browser 7/7, Customers PASS,
inner/outer exit 0 as recorded/confirmed, export and inner/outer cleanup PASSED.
Both reused their declared caches; neither is a cold build. The Jordan export
was checked against all17 selected owner revisions and the immutable lock, with
the product privacy checker; independent-validation.json records the checks
and hashes of all7 received public files. No test was rerun to produce this record.

Jordan Ramirez Gallego's confirmation was relayed by the project user. See
confirmation-and-incident.md for its exact authority and the post-run archive
incident. Owner review, main approval, promotion, release/tag publication and
formal validation-method adoption are separately attributable decisions.
The project user adopted the two-run method for this exact acceptance on
2026-11-02; see method-adoption.md for the decision and retained limits.

The14 delivered tags and3 explicit candidate selections retain their original
identities. Sales API has reached main; Products Portal's selected QA tree
matches main3a819f8c4bfd8b9205efee3848f5cbf5461960b1 (v2.0.1). Worker9e56383d328866f962abddee8fae45322aff5aa8
matches QA82891eeb0c8560eedf149336366746b14289cb3f but differs from
mainca6d3d4bd641688e9f4e5cf16c3fb958a5a004ca. Its remaining main promotion
and release/tag gates are not supplied by this root acceptance.

The verified-candidate.bundle preserves the exact tested Git object without
inventing a release tag. It requires public Infra commit 603f21610ad88159abe6a0dc4ddb0c91db4f03a2;
verify/import it only in a private verification clone. Later publication commits
must prove runtime/configuration/lock equality and retain their actual identities;
never relabel these runs as executions of their new SHAs.

The implementation preserves fixed portal phases, rejects arbitrary diagnostic
text, cleans only attributable browser captures, preserves the first exception
and its stage, and rejects stale owner results. TDD records retain their real
scope: some initial RED errors were missing-API errors; later review cases have
explicit behavioral regressions. No retroactive RED or coverage measurement is invented.

History preserves cc359337's 19/21 (Auth/Products DB failures), a6abed87's 20/21
(Auth failure with observed auth.docker.io DNS/metadata error), and the later
preparation failure with no suites during cache overlap. Those outcomes stay
failed; the DNS observation does not explain historical DB or portal failures.
This acceptance and independent reproduction do not automatically close HU-INF-02.
