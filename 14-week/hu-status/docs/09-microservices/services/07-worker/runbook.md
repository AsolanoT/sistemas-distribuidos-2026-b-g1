# Runbook — synkro-worker

> Operator procedure for the selected reviewed candidate, with explicit target
> and protected access. No hosted production URL/on-call automation is invented.

**Service:** synkro-worker. **Repository:** [owner](https://github.com/code-corhuila/synkro-worker). **Last updated:** 2026-11-02. **Inspected delivery:** [current acceptance and merge audit](../../../15-project-control/infra-final-acceptance-2026-11-02.md).

---

## Run-scoped opening contract — preparation boundary

The [service record](README.md#responsibility) distinguishes the historical foundation from the current main job and run-scoped contract. Commands below apply only to the explicitly selected reviewed root/environment. [Accepted ADR-018](../../../05-architecture/decisions/records/ADR-018-low-stock-alert-idempotency-per-run.md) is not implemented by editing this runbook or restarting an old image.

Identify the exact Worker source/image before evaluating the implemented policy and its effects. Follow [ADR-018 response semantics and Worker interpretation](../../../05-architecture/decisions/records/ADR-018-low-stock-alert-idempotency-per-run.md#worker-interpretation); a valid RESOLVED result does not confirm OPEN reconciliation.

Do not clear idempotency rows, reopen a resolved resource, invent another same-run key, reset volumes or change the API contract as an operational workaround. Timeout does not prove rollback. The [test plan](../../../11-quality/testing-strategy.md#low-stock-run-key-scenarios) specifies the cases; this runbook records no new execution.

## 1. Quick service information

| Field | Value |
|-------|-------|
| Local port | None |
| Production/Staging URL | Not established; environment definition/branch is not deployed URL |
| Dashboard | Candidate Grafana tooling only; complete instrumented service dashboard not established |
| Alert channel | Actual team coordination + GitHub incident record; no installed PagerDuty/Slack integration claimed |
| Escalation | Development team/affected owner; AsolanoT technical coordination, SantiagoPlazas2005 operations coordination, using existing project contacts |
| Target RTO/RPO | Not ratified or measured; persistent recovery remains TD-022 |
| Delivery state | Real job/run contract promoted to main; v2.0.0 published; review and closure gates remain separate |

---

## 2. Verify the service is healthy

Identify the root/lock/environment and keep the normal exposure/credential guards. From the reviewed Infra root:

```bash
python scripts/synkro.py status dev
docker ps --filter label=com.docker.compose.project=synkro-dev --filter label=com.docker.compose.service=synkro-worker --format '{{.ID}} {{.Status}}'
```

Only the selected engine/container is established by those commands. For the diagnostic context explicitly described below:

```bash
# Worker has no HTTP health endpoint. Inspect the selected process/container only.
```

No /health endpoint. Inspect container/process state and scheduler logs; neither certifies low-stock work. Correlate run logs/counters with Products alert state and the attributed five-step root evidence; process state alone is not low-stock business acceptance. Use the actual owner README and [release evidence](../../../10-devops/releases/2.0.0.md); no new runtime result is claimed.

---

## 3. Frequent alerts and what to do

### Alert: Job failure or unexpected business result

Worker has no inbound HTTP listener, but its real job makes outbound Products requests. Check protected startup configuration, process status and safe run counters/correlation. Inspect Products response categories through restricted diagnostics: authorization failures stop the run, transient errors have bounded attempts, and a valid RESOLVED opening is pending reconciliation. Do not count an unconfirmed mutation as successful; TD-019 retains its own acceptance/closure scope.

Record safe UTC, available correlation, exact revisions and the last relevant change using restricted logs/evidence. Automated service instrumentation/notifications remain TD-006. Never publish expanded Compose, process environment, secrets or raw credential-bearing diagnostics. The [decision record](decisions.md#consequences-and-unresolved-implementation) centralizes unresolved implementation.

### Alert: Job does not finish within RUN_TIMEOUT

Check the sequential scheduler and whether the job observes context cancellation. RUN_TIMEOUT defaults to 2m and is cooperative: it does not forcibly stop an uncooperative job. LOW_STOCK_EVERY defaults to 15m. No HTTP latency percentile, business completion guarantee or measured job SLO is established; TD-020 retains the panic/cancellation boundary.

### Alert: Container exits or restarts

Inspect process exit and scheduler logs. A panic inside a job is recovered per run and logged; a process exit still needs its own diagnosis. Cancellation remains cooperative. No HTTP health endpoint or automatic business recovery is delivered. Preserve other users' containers/volumes/network; no broad prune/rebuild or Kubernetes procedure applies.

---

## 4. Procedures by component

### 4.1 Database

Not applicable: this component has no database, migration history, grants to verify or own data backup. Do not run another owner's migrations or data recovery from this runbook.

### 4.2 External dependencies

There is no incoming HTTP/JWT-validation path. The real outbound Products adapter uses the protected SERVICE_TOKEN with products:read, stock-alerts:read and stock-alerts:write. It retries transient failures within configured attempt/backoff/time limits, does not retry permanent authority rejection, and never accesses Products storage directly. Preserve the selected token audience/permissions; no Circuit Breaker or hard cancellation is inferred.

---

## 5. Maintenance operations

### 5.1 Scale the service

The current process schedules sequentially, but multiple Worker replicas can make overlapping observations and requests. No cross-replica job coordination or HA acceptance is established. Before adding replicas, review and verify the actual run identity/idempotency/coordination limits under the required job scope. Use the reviewed root/environment control; this record supplies no unvalidated scaling command.

### 5.2 Emergency deploy (hotfix)

Use the owner's protected hotfix/PR path, exact validated revision and [Git conventions](../../../00-governance/git-conventions.md). Main approval/check requirements remain; operator urgency is not their waiver. Startup/update follows [local setup](../../../10-devops/local-setup.md) with its exact reviewed root/lock, rather than an arbitrary selection of latest branches.

### 5.3 Rollback

Prefer a reviewed compatible forward fix. Use a reviewed compatible Worker image/configuration revision and preserve evidence of scheduler/job outcomes. Worker owns no database, migrations or persistent business records. Do not restore or modify Products data through Worker rollback, and do not claim that replacing the process reverses already committed alert effects. Deployment rollback follows the protected owner/root path; there is no component database restore step.

---

## 6. Communication during incident

| Event | Channel | Sample record |
|-------|---------|---------------|
| Detection | Actual team channel + GitHub incident | Safe service/environment/root/owner revisions, UTC, symptoms and correlation |
| Update | Same recorded coordination | Operator, bounded action/result, remaining uncertainty; no fabricated ETA |
| Resolution | Incident and affected stakeholders | Verified process/job outcome and its business limits, duration, remaining follow-up/owner |

---

## 7. Post-incident checklist

- [ ] Verify scheduler/job outcome and observed Products effects; keep unverified scenarios and review/closure gates explicit.
- [ ] Preserve safe exact revision/command/scope/result and restricted evidence references.
- [ ] Record actual resolution/remaining uncertainty under [incident management](../../../13-operations/incident-management.md).
- [ ] Coordinate follow-up with existing [technical backlog](../../../15-project-control/technical-backlog.md), without inventing new HU IDs.
- [ ] Restore protected collection/monitoring where required and review scope-specific recovery before resuming the scheduler.
