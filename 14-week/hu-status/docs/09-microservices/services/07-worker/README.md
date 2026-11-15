# synkro-worker

> SynkroTech service record, reconciled after main promotion — 2026-11-02.
> Component delivery is distinct from an accepted/deployed full platform.

---

## Responsibility

The real scheduled job reads Products and opens or resolves low-stock alerts through its public SERVICE APIs. Main now contains the same source tree as the selected QA candidate.

The Week 12 scheduler foundation and the original QA daily-key job are historical deliveries. On 2026-11-02, Worker PRs #23–#26 promoted the later QA tree to main, including [Accepted ADR-018](../../../05-architecture/decisions/records/ADR-018-low-stock-alert-idempotency-per-run.md) run identity, frozen intentions, pending reconciliation and the separate total-work-budget correction. The [current acceptance and merge audit](../../../15-project-control/infra-final-acceptance-2026-11-02.md) records exact commit/tree identities, source inspection, controlled and real execution boundaries, and actual review gaps. This source delivery does not itself close HU-WRK-02/#265 or its debt/release gates.

---

## Location in the architecture

| Field | Value |
|-------|-------|
| Number in catalog | 07 |
| Local port | None; internal service ports are not localhost bindings |
| Repository | [synkro-worker](https://github.com/code-corhuila/synkro-worker) |
| Current main identity | [current acceptance and merge audit](../../../15-project-control/infra-final-acceptance-2026-11-02.md); the Week 12 main remains historical in the release ledger |
| Owner team | Development team, as recorded in domain-map.md and context contacts; no fixed domain service owner is invented |
| Coordination / contact | [AsolanoT](https://github.com/AsolanoT), existing technical lead and DOCS-97 assignee; JordanRG420 requested peer reviewer. This is not a fabricated review or staffed on-call assignment |
| DB engine | None |
| Communicates with | Products public APIs through the Worker SERVICE credential; no direct database access |
| Consumed by | Scheduler ticks and SIGINT/SIGTERM; no HTTP listener |
| Status | Real job/run contract promoted to main; v2.0.0 published; reviews and closure retain their own gates |

---

## Responsibilities (what this service DOES)

Sequential ticks (15m default), cooperative run timeout (2m) and safe signal shutdown when the job observes context. Each run uses a validated UUID, frozen opening intentions and a shared open/resolve element budget. Valid RESOLVED opening replies count as pending reconciliation; logs do not claim OPEN success. Two exact-root runs observed real opening, repeat deduplication, Worker-driven resolution, restart/same-day reopening and old-key replay.

## Out of scope (what it does NOT do)

This component has no own business store or migration runner. No broker/event contract is adopted. See [consequences and unresolved implementation](decisions.md#consequences-and-unresolved-implementation) for the service-specific gaps; the [runbook](runbook.md) gives the applicable operational actions.

---

## How to run it locally

Use [Local setup](../../../10-devops/local-setup.md) against the exact [release/candidate lock](../../../10-devops/releases/2.0.0.md), protected inputs, owning migrations and initial ADMIN procedure. Infra main/qa/develop now contain the composed delivery. Keep the exact root and immutable owner pins from the [current acceptance and merge audit](../../../15-project-control/infra-final-acceptance-2026-11-02.md); an arbitrary all-main checkout is not the accepted selection. From that reviewed root:

```bash
python scripts/synkro.py up dev
python scripts/synkro.py status dev
docker ps --filter label=com.docker.compose.project=synkro-dev --filter label=com.docker.compose.service=synkro-worker --format '{{.ID}} {{.Status}}'
```

These are supported candidate operation/status commands, not executions performed by this documentation change. status checks the selected engine; container state alone is not synkro-worker business acceptance. The [runbook](runbook.md) gives diagnostic context and recovery boundaries.

---

## Related documents

- [Data model](data-model.md), [events](events.md), [decisions](decisions.md), [runbook](runbook.md)
- [API guidelines](../../../07-api/guidelines.md) and owning repository configuration; no new public contract
- [Domain map](../../../02-domain/domain-map.md), [canonical data](../../../06-data/models.md), [catalog](../../service-catalog.md)
- [Navigation and portal scope](../../../12-ux-ui/navigation-map.md), [release evidence](../../../10-devops/releases/2.0.0.md)
