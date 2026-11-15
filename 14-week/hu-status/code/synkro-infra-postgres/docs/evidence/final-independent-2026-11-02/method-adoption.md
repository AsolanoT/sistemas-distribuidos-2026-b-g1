# Acceptance-method adoption — HU-INF-02, 2026-11-02

The project user coordinating this acceptance explicitly selected Option B in
this working session on 2026-11-02. The confirmation was: “Sí, adoptar las dos
corridas para esta aceptación” (adopt the two runs for this acceptance).

Scope: the full-composition validation gate for exact root
1860d22ba026a1ccb67cf5dfa02bfcbc5db5b593, tree
88fe440076d38b8191dfdb2e301e9a221bb6ca12, lock SHA-256
241eae7136c23f96c336959c39ffba184f16351bb768e873cc6beccaf5a56c28.
The two runs are the local and Jordan independent full executions indexed in
README.md and their unchanged public exports. Both passed 21/21.

Options considered: A, execute the authenticated private-integration workflow
with approved private-dependency access; B, accept the two version-locked,
isolated executions with independently exchanged and verified public evidence.
Dominant criterion: independently reproducible exact object identity and
attributed functional results for this acceptance round.

Accepted cost: both runs reused caches; no cold-build measurement, persistent
QA/main provisioning, private-integration workflow execution, SLA or RTO/RPO
is established. Host inventories and Jordan's outer process exit remain
report-confirmed facts, not newly reproduced measurements. Existing CI
statuses retain their real outcomes; this decision neither changes them nor
waives protected-branch checks.

Consequence: the method-selection gate may be recorded as adopted for this
candidate. Required peer and ariel5253 reviews, ordered promotions, owner
release/tag decisions, documentation publication and HU closure retain their
own gates. This is a user-confirmed method decision, not Jordan's report
confirmation, a forged PR approval, an ADR change or a release authorization.
