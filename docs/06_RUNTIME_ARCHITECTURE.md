# Phase 6 - Production Runtime Design

## 1. Runtime objectives

The production runtime must keep commercial operations available, tenant-safe,
observable, recoverable, and governable across shared SaaS, dedicated enterprise,
sovereign, on-premises, hybrid, and air-gapped deployments.

The runtime is designed around these principles:

1. Accept long-running work durably before reporting acceptance.
2. Keep business state out of stateless web and worker processes.
3. Treat tenant, actor, classification, contract version, and trace context as mandatory.
4. Fail closed for authorization, consent, audit, evidence, and governance uncertainty.
5. Isolate failures by capability, connector, queue, tenant, and deployment cell.
6. Discover plugins as metadata before any executable code is loaded.
7. Make configuration, release, recovery, and administrative action versioned and
   auditable.
8. Rehearse restoration and failover using measurable recovery objectives.

## 2. Production runtime topology

```text
Users and external systems
  -> DNS/CDN/WAF/load balancer
  -> workspace web and API gateway
  -> BFF and commercial core APIs
       -> PostgreSQL / Redis / object storage / search
       -> transactional outbox -> event broker
       -> durable workflow service -> domain workers
                                   -> connector workers
                                   -> notification workers

Control plane
  -> identity and policy
  -> configuration and feature flags
  -> secrets and key management
  -> capability registry and plugin lifecycle
  -> deployment and release controller

Operations plane
  -> logs, metrics and traces
  -> audit, evidence and replay
  -> health, SLOs and alerting
  -> backup, restore and disaster recovery
```

The data plane serves tenant workloads. The control plane changes runtime behavior. The
operations plane observes and recovers the platform. A control-plane outage must not
silently grant authority or corrupt tenant work.

## 3. Required runtime area summary

| Area | Primary objective | Accountable owner |
|---|---|---|
| Environment structure | Separate delivery stages and production failure domains | Platform Engineering |
| Configuration management | Version and safely roll out non-secret runtime settings | Platform Engineering |
| Secrets management | Protect and rotate credentials and cryptographic material | Security Engineering |
| Logging | Produce structured diagnostic records without data leakage | Service Owners |
| Monitoring | Detect user impact, capacity risk, and SLO consumption | SRE |
| Audit trails | Preserve immutable evidence of consequential activity | Security and Governance |
| Health checks | Admit traffic and work only when a component is safe | Service Owners |
| Scaling | Add capacity fairly without violating ordering or tenant limits | SRE and Data Platform |
| Tenant isolation | Prevent cross-tenant access and noisy-neighbor impact | Security and Platform |
| Plugin loading | Load only verified extensions using an appropriate isolation model | Capability Platform |
| Module discovery | Find and resolve compatible modules without executing them | Capability Registry |
| Runtime observability | Correlate technical, business, workflow, AI, and connector signals | SRE and Product Operations |
| Recovery strategy | Restore service and data within approved objectives | SRE, Data, Security |

## 4. Detailed runtime design

## 4.1 Environment structure

**Purpose:** Separate development, verification, release, production, and recovery
activities so untrusted code, credentials, or data cannot cross environment boundaries.

| Environment | Purpose | Data policy | External connectivity | Promotion rule |
|---|---|---|---|---|
| Local | Developer workflow and fast contract tests | Generated data only | Emulators and local adapters | Developer checks |
| Development | Shared integration and rapid feature delivery | Synthetic or strongly masked | Provider sandboxes | Automated build and tests |
| Test | Functional, contract, security, tenancy, migration, and failure tests | Deterministic fixtures | Stubs plus selected test accounts | Required test evidence |
| Staging | Production-like acceptance, load, migration, and recovery rehearsal | Masked or approved non-production data | Non-production grants | Release candidate approval |
| Production | Live tenant workloads | Classified tenant data | Approved production endpoints | Signed artifact and change approval |
| Recovery | Restore, failover, and continuity validation | Encrypted copies or replicas | Controlled failover endpoints | Recovery authorization |

Production is divided into deployment cells. A cell contains ingress, APIs, worker pools,
data stores, broker partitions, keys, and observability routing for a bounded tenant set
or dedicated tenant.

```text
Global routing and control metadata
  -> Cell A: shared SaaS tenant cohort
  -> Cell B: shared SaaS tenant cohort
  -> Cell C: enterprise dedicated tenant
  -> Cell D: sovereign or government deployment
```

**Production controls:**

- Production and non-production use separate cloud accounts/subscriptions, networks,
  identity applications, keys, secret stores, databases, and provider credentials.
- Promotion uses the same signed immutable artifact; no rebuilding between stages.
- Environment differences are declarative bindings, not source-code branches.
- Database and event migrations are rehearsed in staging with compatibility windows.
- Production access uses just-in-time elevation, reason, expiry, and audit.
- Recovery is a real target environment or isolated restore location, not a document.

**Failure behavior:** A lower environment cannot route to production data or endpoints.
Failure in one production cell is contained; global routing stops new traffic to an
unhealthy cell. Promotion stops if environment policy, evidence, or artifact identity
does not match.

## 4.2 Configuration management

**Purpose:** Manage non-secret runtime behavior as versioned, validated, reviewable data.

| Configuration class | Examples | Source and handling |
|---|---|---|
| Build metadata | supported contracts, compiled first-party modules | Immutable image/package metadata |
| Environment | service endpoints, region, queues, storage bindings | Declarative deployment repository |
| Tenant | capabilities, quotas, locale, retention, residency | Audited control-plane store |
| Feature | rollout percentage, tenant cohort, kill switch | Feature-management service |
| Policy | permissions, consent, approvals, classifications | Signed policy bundles |
| Connector | mappings, sync frequency, provider limits | Encrypted connector configuration |
| Runtime tuning | worker concurrency, timeouts, circuit thresholds | Validated operational configuration |

Configuration precedence is deterministic:

```text
Safe platform default
  -> deployment profile
  -> environment
  -> tenant policy
  -> capability configuration
  -> temporary operational override
```

A lower-precedence layer cannot broaden authority granted by policy. Temporary overrides
require an owner and expiry.

**Change path:**

1. Validate schema, type, range, dependency, and policy.
2. Produce a difference preview and identify affected cells, tenants, and modules.
3. Require approval based on risk.
4. Store a new immutable version.
5. Roll out through canary or selected tenant cohort.
6. Observe health and business guardrails.
7. Continue, pause, or automatically restore the previous version.

**Failure behavior:** Invalid or unsigned configuration is rejected. Services retain the
last known valid version during control-plane interruption. Security-sensitive
configuration that expires fails closed. Configuration changes never require editing
container files manually.

## 4.3 Secrets management

**Purpose:** Protect credentials, signing keys, encryption keys, certificates, and other
sensitive runtime material throughout creation, use, rotation, and revocation.

**Storage and access:**

- Store secret references in manifests and configuration, never secret values.
- Prefer workload identity and short-lived credentials over static secrets.
- Use a managed secret store or Vault-compatible service backed by KMS/HSM controls.
- Scope secrets by environment, tenant, connector account, service, and purpose.
- Deliver secrets at runtime through authenticated APIs, sidecars, or memory-backed
  mounts; do not bake them into images.
- Restrict decryption using workload identity and network policy.
- Separate data-encryption keys from key-encryption keys and support tenant-specific keys
  where required.

**Rotation:**

```text
Create new version
  -> make both old and new valid during overlap
  -> update workloads gradually
  -> verify use of new version
  -> revoke old version
  -> retain non-secret rotation evidence
```

**Protection controls:** Secret scanning runs in source, build artifacts, logs, support
bundles, and configuration. Error and telemetry pipelines redact tokens, credentials,
cookies, authorization headers, signed URLs, and sensitive provider payloads.

**Failure behavior:** Missing or expired secrets prevent only dependent capability
startup or action. Revocation suspends new connector work and preserves the queue.
Break-glass access is time-limited, independently approved, visible to security, and
separately audited. Air-gapped deployments use a local secret service and offline key
recovery ceremony.

## 4.4 Logging

**Purpose:** Produce searchable, structured diagnostic records while minimizing privacy,
security, and tenant-isolation risk.

Every log entry uses a versioned schema and includes, where applicable:

- timestamp, severity, environment, region, cell, service, version, and instance;
- tenant partition or approved pseudonymous tenant reference;
- trace ID, span ID, request ID, workflow ID, execution ID, and correlation ID;
- actor or workload type and approved identifier;
- capability, module, connector, operation, contract version, and schema version;
- outcome, stable error code, latency, attempt, retry reason, and dependency.

Logs exclude secrets, authorization material, passwords, raw regulated records, full
message bodies, unrestricted model prompts, and document contents. Sensitive identifiers
are redacted, tokenized, or hashed according to use.

**Pipeline:**

```text
Service stdout/event
  -> local collector with schema and redaction
  -> encrypted transport
  -> tenant-aware centralized log store
  -> retention and access policy
  -> search, dashboard, alert or approved support bundle
```

**Operational rules:** Logging is non-blocking for ordinary diagnostics. Security and
governed action evidence uses the audit path, not best-effort application logs. Sampling
may reduce successful high-volume diagnostics but never removes errors, security events,
audit references, or selected traces needed for SLO analysis.

**Failure behavior:** Collector backpressure uses bounded local buffering and sampling.
Applications do not crash because a diagnostic log sink is unavailable. They do fail
closed when a separately required audit or evidence write cannot be durably accepted.

## 4.5 Monitoring

**Purpose:** Detect user-visible degradation, SLO consumption, data-integrity risk,
security boundary failure, and insufficient capacity before commercial work is lost.

**Golden signals:**

- Traffic: requests, commands, events, workflows, jobs, webhooks, and AI operations.
- Errors: rate by service, capability, tenant tier, dependency, and stable taxonomy.
- Latency: API, database, workflow schedule-to-start, activity, connector, notification,
  search, and projection freshness.
- Saturation: CPU, memory, database connections, locks, disk, broker lag, queue age,
  worker utilization, rate limits, and thread/event-loop pressure.

**Business and control signals:**

- lead-routing SLA, approval age, proposal failure, campaign activation delay;
- outreach delivery, bounce, complaint, opt-out, and channel quality;
- connector freshness and reconciliation drift;
- dead letters, workflow retries, stuck executions, and compensation failures;
- evidence capture failure and audit pipeline delay;
- tenant-isolation denials and suspicious authorization patterns;
- AI grounding coverage, citation failure, tool denial, and human rejection;
- plugin health, compatibility, disablement, and tenant impact.

**SLO model:** Each critical user journey has a service-level indicator, objective,
measurement window, error budget, owner, dashboard, alert, and runbook. Availability is
not measured only at the load balancer; successful completion and freshness matter.

**Alert policy:**

| Severity | Trigger | Response |
|---|---|---|
| Page | Fast SLO burn, security boundary failure, data-loss risk, critical backlog | Immediate on-call response |
| Urgent ticket | Slow burn, degraded dependency, expiring capacity or credential | Same-day owner action |
| Planned work | Long-term capacity, drift, non-urgent reliability issue | Prioritized backlog |

**Failure behavior:** Monitoring loss is itself monitored through independent heartbeat
and dead-man signals. Alerts are deduplicated, grouped by root impact, routed by ownership,
and linked to a tested runbook.

## 4.6 Audit trails

**Purpose:** Create immutable, queryable evidence of who or what performed a
consequential action, under which policy and approval, against which version, and with
what result.

Audited actions include authentication changes, permission and policy changes, tenant
administration, data export/deletion, customer and financial commitments, campaign or
content publication, outreach, plugin lifecycle, configuration changes, production
operations, recovery, and break-glass access.

Minimum audit record:

```json
{
  "audit_id": "audit_...",
  "timestamp": "2026-06-22T12:00:00Z",
  "tenant_id": "tenant_...",
  "actor": {"id": "user_...", "type": "human"},
  "trace_id": "trace_...",
  "execution_id": "exec_...",
  "capability": "proposal-management",
  "action": "proposal.send",
  "resource": {"type": "proposal", "id": "proposal_...", "version": "17"},
  "policy_decision_id": "policy_...",
  "approval_id": "approval_...",
  "input_hash": "sha256:...",
  "output_hash": "sha256:...",
  "outcome": "SUCCEEDED",
  "evidence_reference": "evidence_..."
}
```

**Integrity and access:**

- Append-only storage with encryption, retention lock, hash chaining or signed batches.
- Separate write and read authority; service owners cannot alter their audit history.
- Tenant, classification, purpose, and auditor-role access controls.
- Time synchronization and explicit source clock metadata.
- Export produces a signed evidence bundle and an audit event.
- Evidence, lineage, replay, handover, and certification remain distinct but linked.

**Failure behavior:** High-impact actions require durable audit intent before execution
or atomic evidence through the workflow. If audit integrity is unavailable, protected
mutations fail closed. Read-only low-risk activity may continue according to policy.

## 4.7 Health checks

**Purpose:** Determine whether a process is alive, initialized, safe to receive traffic,
and able to perform a specific capability.

| Probe | Question answered | Failure response |
|---|---|---|
| `/live` | Is the process/event loop responsive? | Restart after threshold |
| `/startup` | Are configuration, contracts, migrations, and required assets loaded? | Block startup |
| `/ready` | Can this instance safely accept its assigned traffic or tasks? | Remove from routing |
| Dependency check | Is the required behavior and compatible version available? | Degrade or block affected capability |
| Workflow heartbeat | Is the worker actively polling and progressing? | Reassign task and alert |
| Connector health | Are auth, quota, latency, delivery, and freshness acceptable? | Suspend action or mark stale |
| Policy health | Is a current verified policy bundle available? | Fail closed for protected action |
| Audit/evidence health | Can required records be durably accepted? | Block governed mutation |
| Tenant synthetic check | Can a synthetic tenant complete a critical journey? | Alert on functional failure |

Probes have strict timeouts, do not mutate business data, and distinguish mandatory from
optional dependencies. A shallow TCP connection is not sufficient; behavioral probes
record observed version, compatibility, latency, last success, and failure reason.

**Failure behavior:** Liveness does not fail because an external provider is down.
Readiness fails only for dependencies required by that instance's assigned work.
Repeated probe flapping triggers stabilization and operator review rather than endless
restart loops.

## 4.8 Scaling

**Purpose:** Match capacity to workload while preserving tenant fairness, ordering,
idempotency, cost controls, and database safety.

| Runtime component | Scaling approach | Primary signal |
|---|---|---|
| Workspace web, BFF, API | Stateless horizontal replicas | concurrency, latency, CPU |
| Domain workers | Queue-specific pools | oldest work age, backlog, schedule delay |
| Workflow workers | Task-queue and capability pools | schedule-to-start and execution lag |
| Connector workers | Provider and tenant-class pools | provider quota, queue age, error rate |
| Notification workers | Channel-specific queues | oldest message age and throughput |
| PostgreSQL | Connection pooling, vertical scale, partitioning, read replicas | connections, locks, CPU, IO, lag |
| Event broker | Partition and consumer-group scale | partition lag and throughput |
| Redis | Memory-aware clustering or sharding | memory, eviction, operation latency |
| Search | Shards and replicas by residency and load | query/index latency and storage |
| Analytics | Independent batch and stream compute | data delay and job duration |

**Fairness and backpressure:**

- Per-tenant quotas, weighted fair queues, payload limits, and concurrency budgets.
- Separate queues for latency-sensitive, bulk, recovery, and low-priority work.
- Provider-specific rate limits are respected even when local capacity is available.
- Backpressure begins at intake before database or broker exhaustion.
- Autoscaling has minimums, maximums, stabilization windows, and safe scale-down drain.
- Ordering is requested only where business semantics require it.

**Failure behavior:** The platform sheds optional and bulk work before critical commands.
A noisy tenant is throttled or moved to an isolated pool. Scaling does not bypass
provider limits or multiply duplicate work.

## 4.9 Tenant isolation

**Purpose:** Prevent one tenant from reading, changing, inferring, delaying, or exhausting
another tenant's data and runtime resources.

Isolation is applied at every boundary:

| Boundary | Control |
|---|---|
| Identity | Tenant and actor claims cryptographically bound to token |
| Gateway | Token tenant must match route and request context |
| Application | Immutable tenant context and repository/command checks |
| Workflow and jobs | Tenant embedded in execution and validated at every activity |
| Database | Tenant column plus default-deny row policy, or dedicated schema/database |
| Cache | Tenant-prefixed keys; no unscoped scans |
| Search | Mandatory tenant filter and tenant-aware index/shard strategy |
| Object storage | Tenant prefix/bucket, ACL, and encryption policy |
| Events | Tenant envelope, topic/consumer authorization, and dead-letter partition |
| AI | Permission-filtered retrieval, tenant-specific context, controlled prompt logging |
| Telemetry | Tenant partition or approved pseudonymization and scoped access |
| Capacity | Quotas, weighted fairness, rate limits, and dedicated pools where required |

Isolation tiers:

```text
Shared row-isolated SaaS
  -> dedicated tenant schema or database
  -> dedicated deployment cell
  -> sovereign/on-premises/air-gapped environment
```

**Administrative access:** Support impersonation requires a case, reason, approval,
scope, expiry, visible banner, and audit. It never reveals secrets or bypasses
classification policy.

**Verification:** Automated tests attempt cross-tenant reads, writes, cache access,
search, event consumption, object access, exports, AI retrieval, and telemetry queries.
Production canaries verify isolation with synthetic tenants.

**Failure behavior:** Missing or inconsistent tenant context is rejected, never inferred.
Tenant routing mismatch fails before domain access. Suspected leakage isolates the
affected cell or tenant and starts the security recovery procedure.

## 4.10 Plugin loading

**Purpose:** Enable attachable capabilities without allowing unverified code,
permissions, dependencies, or migrations to compromise the core platform.

Loading models are selected by trust and risk:

| Model | Appropriate use | Isolation |
|---|---|---|
| Configuration only | Fields, templates, workflows, policy packs | No executable plugin code |
| Remote capability service | Preferred third-party or independently scaled module | Network, identity, quota, and contract boundary |
| Sandboxed WASM/function | Narrow deterministic transformation | CPU, memory, time, IO, and capability limits |
| In-process trusted module | First-party code released with platform | Same process; highest review threshold |

**Load sequence:**

```text
Approved manifest
  -> verify signature, checksum and publisher
  -> verify SBOM, vulnerability and license policy
  -> resolve contract and dependency compatibility
  -> review permissions, data classes and egress
  -> validate migrations, health and rollback
  -> install disabled
  -> enable for canary tenant
  -> observe health and guardrails
  -> expand tenant rollout or automatically disable
```

Plugins cannot request undeclared secrets, network destinations, database schemas,
events, UI slots, AI tools, or permissions. The host grants an explicit subset of the
manifest request.

**Lifecycle:** Enablement is tenant-scoped. Upgrade supports compatibility windows and
draining. Disablement stops new work, drains or compensates workflows, unregisters
routes and consumers, and preserves business and audit history. Uninstall does not
automatically delete data.

**Failure behavior:** Crash loops, SLO burn, policy violation, signature mismatch, or
incompatible dependency trigger a kill switch and tenant-scoped disablement. Third-party
plugin failure cannot make the capability registry, authorization, or core API
unavailable.

## 4.11 Module discovery

**Purpose:** Discover available capability metadata, determine compatibility, and build
a tenant-specific module graph without executing plugin code.

Discovery sources include:

- signed first-party registry;
- approved private enterprise registry;
- tenant-approved remote capability catalog;
- offline signed bundle for sovereign or air-gapped deployments.

Each discovered manifest declares:

- capability ID, semantic version, publisher, signature, and artifact digest;
- required platform-contract range and deployment profiles;
- APIs, events, UI contributions, commands, permissions, and data classes;
- required and optional dependencies with compatible versions;
- migrations, health probes, configuration schema, secrets, egress, and evidence duties;
- resource requests, support owner, lifecycle hooks, and rollback behavior.

**Resolution process:**

1. Fetch metadata only.
2. Verify trust and manifest schema.
3. Filter by deployment profile and tenant policy.
4. Resolve dependency versions and detect cycles or collisions.
5. Compare requested permissions with grantable policy.
6. Produce a deterministic activation plan and explanation.
7. Require approval before obtaining or enabling executable artifacts.

**Failure behavior:** Duplicate IDs, incompatible contracts, dependency cycles, route or
schema collisions, unknown publishers, expired signatures, or prohibited permissions
produce a rejected plan with reasons. Existing enabled modules continue on their last
verified graph if the registry is temporarily unavailable.

## 4.12 Runtime observability

**Purpose:** Correlate end-user journeys with API calls, database operations, events,
workflows, integrations, AI operations, audit evidence, and infrastructure health.

All telemetry uses OpenTelemetry-compatible context and shared attributes:

- environment, region, cell, deployment profile, service, instance, and version;
- tenant partition, capability, module, connector, workflow, and contract version;
- trace, span, request, correlation, execution, and provider operation IDs;
- data classification, approval state, policy decision, and outcome;
- AI model/provider, operation, tool, grounding status, token/cost class, and safety
  outcome where permitted.

Trace context propagates through:

```text
Browser
  -> gateway and API
  -> database and outbox
  -> event broker
  -> workflow and activities
  -> connector/provider
  -> audit/evidence
  -> refreshed workspace projection
```

**Observability products:**

- service and dependency maps;
- SLO and error-budget dashboards;
- tenant and capability health views;
- workflow and queue views;
- connector freshness and reconciliation views;
- release, configuration, and plugin comparison views;
- AI quality, grounding, denial, latency, and cost views;
- incident timeline with changes and evidence.

**Cardinality and privacy controls:** Raw customer identifiers and payloads are not metric
labels. High-cardinality detail belongs in controlled logs or traces. Sampling is
tail-based for errors and slow journeys. Telemetry access follows tenant, role, purpose,
classification, and retention policy.

**Failure behavior:** Telemetry export is buffered and non-blocking within limits.
Collector health is independently monitored. An observability outage does not grant
permission or suppress audit obligations; high-risk production change may be paused if
required monitoring coverage is absent.

## 4.13 Recovery strategy

**Purpose:** Restore safe service and trustworthy data after component failure, bad
release, data corruption, regional loss, plugin/configuration fault, or security
incident.

Recovery follows:

```text
Detect
  -> contain
  -> preserve evidence
  -> select restore/failover point
  -> restore infrastructure and data
  -> reconcile events, workflows and external effects
  -> validate tenant isolation and business invariants
  -> reopen traffic gradually
  -> monitor and complete post-incident actions
```

| Failure | Recovery strategy |
|---|---|
| Web/API instance crash | Route to healthy replica; restart stateless instance |
| Worker crash | Workflow heartbeat identifies abandoned work; retry idempotently |
| Database transaction failure | Roll back and retry command using idempotency/version checks |
| Database corruption or loss | Point-in-time restore, replay outbox/events, validate invariants |
| Broker outage | Retain outbox; resume publication and consumer checkpoints |
| Lost or corrupt projection | Rebuild from source tables or events and compare counts/hashes |
| Workflow service loss | Restore workflow state, reconcile activities, resume timers |
| Connector outage | Circuit break, retain queue, expose stale state, reconcile before replay |
| Bad configuration | Stop rollout and restore prior signed version |
| Bad plugin | Kill switch, drain, restore compatible version, preserve history |
| Bad schema migration | Roll back only if safe; otherwise apply rehearsed forward fix |
| Region or cell loss | Activate approved failover/restore cell, switch traffic, reconcile lag |
| Evidence mismatch | Block governed continuation, reconstruct lineage, compare hashes |
| Security incident | Revoke credentials, isolate tenant/cell, preserve forensics, restore trusted state |

**Backup design:**

- Encrypted database point-in-time recovery plus scheduled full backups.
- Versioned object storage with retention and deletion protection.
- Configuration, policy, capability manifests, schemas, and deployment definitions
  backed up independently.
- Broker/event retention sized for approved replay windows.
- Key and secret recovery under separate security procedures.
- Backups stored across the required failure domain and tested for readability.

**Provisional recovery objectives:**

| Deployment profile | Target RPO | Target RTO |
|---|---:|---:|
| Standard SaaS | 15 minutes or less | 4 hours or less |
| Enterprise dedicated | 5 minutes or less | 2 hours or less |
| Government or critical | Contract-specific, potentially near-zero | Contract-specific |
| Air-gapped | Defined by local replication/media procedure | Defined by customer runbook |

RPO and RTO become commitments only after business impact analysis, architecture
selection, load testing, and recovery rehearsal.

**Recovery verification:** Restore tests validate record counts, checksums, tenant
isolation, referential invariants, workflow state, outbox/inbox consistency, connector
unknown outcomes, audit chain integrity, search/projection rebuild, and critical user
journeys.

## 5. Release and change operation

Every production change uses an immutable signed artifact and an auditable release:

```text
Build once
  -> sign artifact and SBOM
  -> automated tests and policy checks
  -> staging migration and recovery rehearsal
  -> canary cell or tenant cohort
  -> health, SLO and business guardrails
  -> progressive rollout
  -> complete or automatic rollback/forward fix
```

Database expand-and-contract changes preserve compatibility while old and new versions
coexist. Event and API contracts use additive change, version negotiation, and
deprecation windows. Dangerous changes define a stop condition, rollback or forward-fix
path, and accountable operator before rollout.

## 6. Production readiness gate

A release is not production-ready unless it has:

- passing unit, integration, contract, tenant-isolation, migration, security, load, and
  failure tests;
- immutable signed artifact, provenance, dependency inventory, and SBOM;
- validated configuration schema and secret references;
- startup, readiness, liveness, dependency, workflow, connector, audit, and policy
  health checks;
- SLO dashboards, actionable alerts, ownership, and tested runbooks;
- capacity evidence, quota limits, backpressure, and scaling guardrails;
- database, object, configuration, and key recovery evidence;
- tested rollback or forward-fix procedure;
- plugin compatibility and tenant-canary proof where applicable;
- data classification, privacy, residency, and threat-model review;
- audit/evidence contract verification;
- SHAKTI governance evidence and Parikshak-style independent readiness result where
  required.

## 7. Phase 6 acceptance criteria

1. All 13 requested runtime areas are independently documented.
2. Production and non-production identities, data, networks, keys, and credentials are
   separate.
3. Configuration is schema-validated, versioned, auditable, progressively rolled out,
   and recoverable.
4. Secret values never appear in source, images, configuration, logs, traces, or support
   bundles.
5. Logs, metrics, and traces correlate a journey without exposing sensitive payloads.
6. Protected actions fail closed when authorization, policy, audit, or evidence is
   unavailable.
7. Health probes distinguish liveness, startup, readiness, dependency, workflow,
   connector, policy, and evidence state.
8. Scaling enforces tenant fairness and backpressure before resource exhaustion.
9. Missing tenant context is rejected at every synchronous and asynchronous boundary.
10. Discovery reads metadata only; executable plugin loading occurs only after trust,
    compatibility, permission, dependency, and migration validation.
11. Plugins can be disabled and drained without deleting historical business records.
12. Recovery reconciles data, workflows, events, and uncertain external effects before
    normal traffic resumes.
13. Backup restoration and failover are exercised and measured against approved RPO and
    RTO targets.
