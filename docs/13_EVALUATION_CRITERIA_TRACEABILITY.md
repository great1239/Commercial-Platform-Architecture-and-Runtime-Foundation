# Evaluation Criteria Traceability

## 1. Purpose

This document maps the assignment's eight evaluation criteria to concrete architecture
decisions, deliverables, machine-readable contracts, verification evidence, and known
limitations.

The submission does not treat the criteria as marketing claims. Each criterion is tied
to design artifacts and acceptance conditions that a reviewer can inspect.

## 2. Evaluation summary

| Evaluation criterion | Architecture response | Primary evidence |
|---|---|---|
| Platform thinking | Shared commercial, automation, integration, trust, control, experience, and data planes support many roles and deployment models | Capability Map, Overall Architecture, Architecture v1 |
| Modular architecture | Bounded capabilities own data and expose versioned APIs, events, manifests, dependencies, extension points, and lifecycle behavior | Modular Capability Architecture, capability manifests and indexes |
| Integration readiness | Seventeen explicit anti-corruption adapters define data flow, identity, approval, ownership, failure handling, and reconciliation | Integration Architecture, integration index, OpenAPI/AsyncAPI |
| Scalability | Stateless APIs, partitioned queues, autoscaled workers, cells, quotas, backpressure, database scaling, and tenant fairness | Runtime Architecture, Deployment Blueprint |
| Production readiness | Environments, configuration, secrets, telemetry, audit, health, SLOs, recovery, release gates, and evidence are specified | Runtime Architecture, Validation Report |
| SETU compatibility | Host embedding, token exchange, shared-master ownership, bidirectional adapter, versioned contracts, and deployment portability | Overall Architecture section 21.1, Integration section 4.1 |
| BHIV ecosystem alignment | Identity, Governance, Agentic Fabric, Capability Fabric, Evidence, Replay, TANTRA, and readiness authorities remain separate and interoperable | Source Alignment, Overall Architecture section 21.2 |
| Extensibility | Signed capability packages, plugin isolation models, UI slots, commands, events, AI tools, dependency resolution, and safe lifecycle | Modular Architecture, Runtime plugin/discovery sections, plugin contract |

## 3. Platform thinking

**What the criterion means:** The design should operate as a coherent platform rather
than a collection of disconnected CRM pages or one-off services.

**How the architecture addresses it:**

- Defines 43 modules across six capability domains rather than limiting scope to the
  example module list.
- Separates experience, domain, automation, integration, trust, control, and data
  responsibilities.
- Creates shared platform primitives for identity, policy, workflow, notifications,
  integrations, search, AI, audit, evidence, tenancy, administration, and operations.
- Designs operator workspaces around decisions and work queues while domain capabilities
  remain systems of record.
- Supports standalone, SETU-hosted, BHIV/TANTRA, SaaS, enterprise, government,
  on-premises, hybrid, and air-gapped operation through common contracts.
- Treats governance, evidence, observability, recovery, and lifecycle management as
  platform services rather than late operational additions.

**Reviewer proof points:**

- `docs/01_PLATFORM_CAPABILITY_MAP.md`: 43-module inventory, ownership, decisions,
  outputs, KPIs, and boundaries.
- `docs/02_OVERALL_SYSTEM_ARCHITECTURE.md`: 12-layer architecture and communication
  contracts.
- `docs/04_WORKSPACE_ARCHITECTURE.md`: 11 role-specific operator environments.
- `COMMERCIAL_PLATFORM_ARCHITECTURE_V1.md`: consolidated platform planes and decisions.

**Acceptance test:** A new commercial capability can reuse identity, policy, workflow,
audit, evidence, integration, observability, and workspace composition without
reimplementing them.

## 4. Modular architecture

**What the criterion means:** Major functions should have explicit ownership and be
attachable, replaceable, independently testable, and extractable when justified.

**How the architecture addresses it:**

- Defines 11 required capabilities with owned data, inputs, outputs, APIs, events,
  dependencies, extension points, degraded behavior, and attachment rules.
- Prohibits direct writes to another capability's tables.
- Uses typed in-process ports initially and preserves the same external contracts for
  later service extraction.
- Separates required, optional, extension, and platform dependencies.
- Uses semantic versions, compatibility ranges, deprecation windows, and consumer
  tolerance rules.
- Requires a signed capability manifest declaring permissions, UI slots, workflows,
  configuration, secrets, health, migrations, and evidence obligations.
- Provides lifecycle states for discover, validate, approve, enable, degrade, drain,
  disable, upgrade, and uninstall.

**Reviewer proof points:**

- `docs/03_MODULAR_CAPABILITY_ARCHITECTURE.md`
- `manifests/capability-boundary-index.json`
- `contracts/capability-manifest.schema.json`
- `manifests/proposal-management.manifest.json`
- `docs/10_API_EVENT_AND_PLUGIN_CONTRACTS.md`

**Acceptance test:** An optional capability can be disabled without corrupting another
capability's state, and its failure degrades only declared dependent features.

## 5. Integration readiness

**What the criterion means:** The platform should connect safely to named enterprise and
channel systems under real authentication, approval, failure, and synchronization
conditions.

**How the architecture addresses it:**

- Defines all 17 requested integrations independently.
- Places every provider behind an anti-corruption adapter and provider-neutral domain
  contract.
- Declares inbound and outbound data, system-of-record ownership, authentication,
  authorization, approvals, mapping, delivery, failure handling, and evidence.
- Uses durable inbox/outbox, webhook validation, duplicate detection, idempotency,
  checkpoints, incremental pull, and scheduled reconciliation.
- Handles revoked credentials, missing scope, provider outage, rate limits, invalid
  payloads, out-of-order events, schema changes, partial batches, and uncertain remote
  outcomes.
- Applies consent and policy immediately before email, social, WhatsApp, voice,
  publication, reservation, fulfillment, or financial commitment.
- Avoids unsupported social scraping and limits social behavior to granted provider
  products and APIs.

**Reviewer proof points:**

- `docs/05_INTEGRATION_ARCHITECTURE.md`
- `manifests/integration-index.json`
- `contracts/commercial-platform.openapi.yaml`
- `contracts/commercial-platform.asyncapi.yaml`
- `contracts/event-envelope.schema.json`

**Acceptance test:** If a provider times out after an irreversible action, the connector
queries provider state using the idempotency or remote reference before retrying.

## 6. Scalability

**What the criterion means:** The design should scale traffic, workflows, data, tenants,
and integrations without losing fairness, integrity, or recoverability.

**How the architecture addresses it:**

- Runs web, BFF, and API components as stateless horizontal replicas.
- Scales domain, workflow, notification, and connector workers from queue age,
  schedule-to-start delay, throughput, and provider quotas.
- Separates latency-sensitive, bulk, recovery, and low-priority work.
- Uses tenant quotas, weighted fair queues, concurrency budgets, payload limits, and
  backpressure.
- Applies PostgreSQL connection pooling, vertical scaling, partitioning, read replicas,
  and service extraction only when measurable triggers justify them.
- Partitions event processing by tenant or aggregate only where ordering is required.
- Uses regional deployment cells to contain failure and scale tenant cohorts.
- Scales search, analytics, object storage, and connector pools independently.
- Includes recovery catch-up capacity, not only normal steady-state capacity.

**Reviewer proof points:**

- `docs/06_RUNTIME_ARCHITECTURE.md`, especially Scaling and Tenant Isolation.
- `docs/07_DEPLOYMENT_BLUEPRINT.md`, especially SaaS cells and sizing inputs.
- `docs/02_OVERALL_SYSTEM_ARCHITECTURE.md`, especially extraction rules.

**Acceptance test:** A bulk workload from one tenant is throttled before it exhausts
shared workers, database connections, broker partitions, or provider quotas needed by
other tenants.

## 7. Production readiness

**What the criterion means:** The architecture should describe how the platform is
operated, secured, observed, released, and recovered, not just how application code is
organized.

**How the architecture addresses it:**

- Defines 13 independent runtime areas: environments, configuration, secrets, logging,
  monitoring, audit, health, scaling, isolation, plugin loading, discovery,
  observability, and recovery.
- Separates production and non-production identities, networks, data, keys,
  credentials, and provider accounts.
- Uses immutable signed artifacts, SBOM/provenance, progressive rollout, canaries,
  compatibility checks, and explicit rollback or forward-fix.
- Defines behavioral startup, readiness, liveness, dependency, workflow, connector,
  policy, evidence, and synthetic-journey health.
- Connects technical golden signals to business SLIs, SLOs, error budgets, alerts, and
  runbooks.
- Makes audit and evidence durable prerequisites for protected mutations.
- Defines encrypted backups, point-in-time recovery, projection rebuild, event/workflow
  reconciliation, cell or region failover, RPO/RTO, and restore testing.
- Requires unit, integration, contract, isolation, migration, security, load, and
  failure evidence before production release.

**Reviewer proof points:**

- `docs/06_RUNTIME_ARCHITECTURE.md`
- `manifests/runtime-area-index.json`
- `VALIDATION_REPORT.md`
- `docs/11_SOURCE_ALIGNMENT.md`

**Acceptance test:** A production release cannot proceed without health probes,
dashboards, alerts, runbooks, capacity evidence, recovery proof, signed artifacts, and
compatible contract/migration evidence.

## 8. SETU compatibility

**What the criterion means:** CIOP should operate inside or alongside SETU without
duplicating SETU authority, bypassing identity, or sharing unsafe database ownership.

**How the architecture addresses it:**

- Supports an embedded or linked SETU module through the workspace shell and host
  adapter.
- Uses OIDC token exchange or trusted federation to translate SETU identity into
  tenant-bound CIOP actor context.
- Carries tenant, actor, purpose, trace, audience, and contract version across calls.
- Defines bidirectional flows for tenant context, master references, products, orders,
  invoice state, approved commercial outcomes, and capability links.
- Declares a system of record for every synchronized entity or field.
- Prevents SETU from directly writing CIOP tables and prevents CIOP from absorbing SETU
  master-data authority.
- Uses signed events, workload identity, mTLS, schema validation, conflict review, and
  reconciliation.
- Preserves standalone operation by keeping SETU behind a versioned port.

**Reviewer proof points:**

- `docs/02_OVERALL_SYSTEM_ARCHITECTURE.md`, section 21.1.
- `docs/05_INTEGRATION_ARCHITECTURE.md`, section 4.1.
- `COMMERCIAL_PLATFORM_ARCHITECTURE_V1.md`, deployment and integration decisions.

**Known limitation:** Final SETU API, event, embedding, identity, master-data, and service
level contracts were not provided. Compatibility is architecture-ready but must be
confirmed through a SETU contract workshop and thin vertical-slice integration test.

**Acceptance test:** A SETU-hosted user can open a CIOP workspace through token exchange,
read authorized commercial context, submit an idempotent governed command, and receive a
traceable result without either platform writing the other's private database.

## 9. BHIV ecosystem alignment

**What the criterion means:** CIOP should participate in the BHIV/SHAKTI/TANTRA ecosystem
without redefining or bypassing existing identity, capability, governance, agentic,
evidence, replay, and readiness authorities.

**How the architecture addresses it:**

- Keeps Identity Service authoritative for actors, organizations, roles, service
  identities, and token exchange.
- Uses Capability Fabric for signed manifest discovery, compatibility, tenant
  enablement, and lifecycle status.
- Routes AI and tool invocation through Agentic Fabric and the AI Gateway with bounded
  scopes and no implicit domain authority.
- Uses Governance Service for authority validation, approval requirements, and decision
  receipts.
- Preserves Evidence Service, lineage, replay, handover, and readiness as separate but
  linked authorities.
- Carries deterministic identifiers, artifact hashes, contract versions, trace context,
  approval references, and replay references through governed actions.
- Adopts fail-closed consumption, durable intake, behavioral health, status transitions,
  recovery, and independent readiness patterns from the supplied repositories.
- Uses adapters for external SHAKTI/TANTRA schemas rather than redefining them inside the
  commercial domain.

**Reviewer proof points:**

- `docs/11_SOURCE_ALIGNMENT.md`
- `docs/02_OVERALL_SYSTEM_ARCHITECTURE.md`, section 21.2.
- `docs/05_INTEGRATION_ARCHITECTURE.md`, BHIV platform dependency integration.
- `docs/06_RUNTIME_ARCHITECTURE.md`, audit, evidence, plugin, observability, and recovery.

**Known limitation:** Final Identity Service, Capability Fabric, Agentic Fabric,
Governance, Evidence, and Replay contracts were not supplied. The architecture defines
ports and authority boundaries; implementation compatibility still requires contract
tests against the actual services.

**Acceptance test:** A BHIV-discovered capability can be validated, tenant-enabled,
invoked with a scoped workload identity, governed by an external decision receipt, and
produce linked evidence/replay records without gaining hidden business authority.

## 10. Extensibility

**What the criterion means:** The platform should accept new business capabilities,
providers, workflows, UI panels, AI tools, policies, and deployment bindings without
unsafe core modifications.

**How the architecture addresses it:**

- Defines extension points for every required modular capability and workspace.
- Supports configuration-only, remote-service, sandboxed transform, and trusted
  in-process extension models.
- Registers navigation, panels, cards, queues, commands, alerts, filters, and AI tools
  through signed metadata.
- Requires explicit scopes for data, APIs, events, UI slots, secrets, egress, workflows,
  and evidence.
- Resolves semantic versions, required and optional dependencies, cycles, route
  collisions, schema collisions, and deployment-profile compatibility before loading.
- Uses canary tenant rollout, health guardrails, kill switches, draining, reversible
  configuration, and preserved history.
- Keeps storage ownership with the capability and prevents unrestricted scripts or
  direct access to another capability's state.
- Uses provider interfaces so storage, workflow, identity, telemetry, AI, and deployment
  bindings can change by profile.

**Reviewer proof points:**

- `docs/03_MODULAR_CAPABILITY_ARCHITECTURE.md`
- `docs/04_WORKSPACE_ARCHITECTURE.md`
- `docs/06_RUNTIME_ARCHITECTURE.md`, Plugin Loading and Module Discovery.
- `docs/10_API_EVENT_AND_PLUGIN_CONTRACTS.md`
- `contracts/capability-manifest.schema.json`

**Acceptance test:** A new signed remote capability can add a scoped workspace panel,
API, event consumer, workflow, and command without modifying core domain tables or
receiving undeclared authority.

## 11. Evaluation risks and mitigations

| Risk to evaluation | Mitigation in submission |
|---|---|
| Breadth appears theoretical | Machine-readable indexes, schemas, OpenAPI/AsyncAPI, acceptance tests, and verifier accompany prose |
| Modular claims hide shared-database coupling | Explicit aggregate ownership, repository boundaries, no cross-module writes, extraction criteria |
| Integration list lacks operational realism | Authentication, approval, rate limits, reconciliation, uncertain outcomes, and failure taxonomy are defined |
| Scalability is stated only as horizontal scaling | Tenant fairness, queue-specific pools, cells, backpressure, database limits, and recovery capacity are included |
| Production design omits change/recovery | Signed releases, canaries, SLOs, readiness gate, backups, RPO/RTO, restore and reconciliation are included |
| SETU compatibility is overstated | Missing final contracts are explicitly identified; adapter boundaries and required validation are documented |
| BHIV alignment duplicates ecosystem authority | Identity, governance, capability, agentic, evidence, replay, and readiness remain external authorities |
| Plugin extensibility creates security risk | Metadata-only discovery, signature/SBOM validation, scoped grants, isolation models, canaries, and kill switches |

## 12. Recommended evaluator reading path

1. `SUBMISSION_INDEX.md`
2. `docs/00_ARCHITECTURE_QUICK_REFERENCE.md`
3. `docs/13_EVALUATION_CRITERIA_TRACEABILITY.md`
4. `docs/12_ARCHITECTURE_DIAGRAM_CATALOG.md`
5. `COMMERCIAL_PLATFORM_ARCHITECTURE_V1.md`
6. Numbered detailed documents for the criterion being evaluated
7. `VALIDATION_REPORT.md`
