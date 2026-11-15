# Design Decisions — synkro-worker

> Index of existing accepted decisions and their implementation boundaries.
> This record creates no new ADR or service-local DEC identifier.

---

## Accepted architecture references

| Source | Effect in this service |
|---|---|
| [ADR-006](../../../05-architecture/decisions/records/ADR-006-token-validation-per-service.md), [ADR-007](../../../05-architecture/decisions/records/ADR-007-persistent-saga-and-scheduled-work.md), [ADR-008](../../../05-architecture/decisions/records/ADR-008-cross-cutting-stack.md) | Current sequential scheduler runs the real Products job with SERVICE authority, per-run panic recovery and cooperative cancellation; source delivery and full story acceptance remain distinct. |
| [Decision register](../../../05-architecture/decisions/README.md) | Acceptance, modifications and exact predecessor sections; Accepted texts are immutable |
| [Hexagonal architecture](../../../05-architecture/hexagonal-architecture.md) | Domain/application ports remain separate from I/O adapters where applicable; NGINX is declarative configuration |
| [Release record](../../../10-devops/releases/2.0.0.md) | Frozen owner revisions, actual tag/CI/review state, root candidate and failed/unexecuted gates |

## Accepted run-scoped opening identity

The Week 12 scheduler foundation and the original QA daily-key job are historical deliveries. On 2026-11-02, Worker PRs #23–#26 promoted the later QA tree to main, including [Accepted ADR-018](../../../05-architecture/decisions/records/ADR-018-low-stock-alert-idempotency-per-run.md) run identity, frozen intentions, pending reconciliation and the separate total-work-budget correction. The [current acceptance and merge audit](../../../15-project-control/infra-final-acceptance-2026-11-02.md) records exact commit/tree identities, source inspection, controlled and real execution boundaries, and actual review gaps. This source delivery does not itself close HU-WRK-02/#265 or its debt/release gates.

[ADR-018](../../../05-architecture/decisions/records/ADR-018-low-stock-alert-idempotency-per-run.md#worker-interpretation) specifies run identity, frozen retry input and response-state accounting through a neutral application boundary. The promoted source rejects invalid run identity without a timestamp fallback, freezes retries and records valid RESOLVED replies as pending reconciliation. It also implements the separate shared work-budget correction. The executed scenario scope and TD-019/TD-020 closure remain independently recorded.

## Consequences and unresolved implementation

TD-019 remains unfinished FR-004 Must Have scope, not accepted deferred debt. Main now shares the later QA tree with run-scoped keys, total-work quotas, run correlation and per-run panic recovery. Existing controlled and real results retain their original source/fixture scope; unexecuted edge cases remain unexecuted. No hard timeout is promised, and TD-020 closure requires its own evidence. Neither completion logs nor architectural acceptance proves every alert-reconciliation scenario.

No existing design choice is reopened by this catalog. A later change to an Accepted decision uses a new modifying ADR with its own alternatives/criterion/cost, not an edit here. [Technical backlog](../../../15-project-control/technical-backlog.md) owns precise closing evidence and responsible coordination; listing a defect never accepts/defers required product behavior.

## Review and ownership boundary

Development team ownership comes from [domain map](../../../02-domain/domain-map.md); actual contacts are [context contacts](../../../01-context/overview.md#project-contacts). AsolanoT coordinates this HU and JordanRG420 is its requested reviewer. Neither assignment nor a tag/issue closure invents a permanent on-call rota, actual approval or full-root acceptance.
