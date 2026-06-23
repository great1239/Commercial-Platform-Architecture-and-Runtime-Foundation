# Commercial Platform Architecture v1

> Concise reading path:
> [docs/00_ARCHITECTURE_QUICK_REFERENCE.md](docs/00_ARCHITECTURE_QUICK_REFERENCE.md).
> This document preserves the detailed decisions and constraints behind that summary.
> Consolidated text diagrams and workspace wireframes:
> [docs/12_ARCHITECTURE_DIAGRAM_CATALOG.md](docs/12_ARCHITECTURE_DIAGRAM_CATALOG.md).

## 1. Purpose

The Commercial Intelligence and Operations Platform (CIOP) is a reusable commercial
operating layer. It combines customer records, sales execution, campaigns, outreach,
knowledge, documents, workflow, analytics, and operator workspaces without making any
single deployment model or AI provider part of the domain core.

The platform must work:

- as a standalone product;
- inside SETU ERP;
- as BHIV/TANTRA capabilities;
- in shared SaaS, dedicated enterprise, government, on-premises, hybrid, and air-gapped
  environments.

## 2. Design principles

1. **Capabilities before applications.** Every major function has a manifest, API,
   events, permissions, data owner, UI slots, health checks, and lifecycle.
2. **Domain ownership.** One bounded context owns each business aggregate. Other modules
   use its APIs or events instead of writing its tables.
3. **Contracts over coupling.** REST/JSON handles commands and targeted reads. Events
   handle propagation. Durable workflows handle long-running processes.
4. **Modular monolith before microservices.** The first production release keeps most
   business domains in one deployable unit with enforced module boundaries.
5. **Trust is a plane.** Identity, authorization, approvals, audit, evidence, replay,
   and governance are cross-cutting runtime services, not scattered helper code.
6. **AI is replaceable and bounded.** AI capabilities are accessed through an AI gateway.
   AI never receives implicit write, approval, or release authority.
7. **Tenant context is mandatory.** Tenant, user, purpose, region, and trace context are
   propagated through every request, event, job, log, and evidence record.
8. **Fail closed on authority and integrity.** Missing permissions, invalid contracts,
   broken lineage, hash mismatches, or stale approvals block high-impact actions.
9. **Portable deployment.** Domain code depends on interfaces for identity, storage,
   events, secrets, search, workflow, observability, and AI.
10. **Operational proof.** Important actions emit enough evidence to explain what
    happened, who authorized it, what changed, and how to replay or reconstruct it.

## 3. Recommended macro-architecture

```text
Standalone / SETU / BHIV / Partner APIs
                    |
                    v
Experience: workspace shell, design system, BFF, UI slots
                    |
                    v
Trust edge: gateway, identity, authorization, quotas
                    |
                    v
Commercial core
  CRM | Sales | Campaigns | Outreach | Meetings | Documents | Analytics
          |                         |
          v                         v
Automation                    Integration
workflows, approvals,         connectors, webhooks,
schedules, notifications      registry, event bus
          \                         /
           +----------+------------+
                      v
Data: PostgreSQL, Redis, objects, search, warehouse
                      |
                      v
Governance, AI gateway, evidence, replay, readiness, observability
```

## 4. Logical planes and responsibilities

| Plane | Responsibilities | Must not own |
|---|---|---|
| Experience | workspace composition, navigation, commands, projections, design-system consistency | domain rules or direct database access |
| Edge | routing, authentication, token validation, quotas, coarse policy, threat protection | business workflow decisions |
| Domain | customer, lead, opportunity, proposal, campaign, content, meeting, and document invariants | vendor-specific integrations |
| Automation | durable execution, timers, retries, compensation, approvals, notifications | canonical business records |
| Integration | adapters, mapping, webhooks, connector health, rate-limit control, dead-letter handling | domain truth |
| Control | tenants, capability registry, feature flags, configuration, policy bundles, licenses | business aggregates |
| Trust | governance, audit, evidence, lineage, replay, readiness, AI guardrails | hidden business authority |
| Data | transaction, cache, search, object, events, analytics, backups | cross-domain writes without an owner |

## 5. Communication model

### Synchronous

Use synchronous APIs when the caller needs an immediate answer:

- command acceptance and validation;
- permission and policy checks;
- single-domain reads;
- short-lived calculations;
- connector authorization setup.

Rules:

- external APIs are versioned under `/api/v1`;
- commands require `Idempotency-Key`;
- all calls carry `traceparent`, `X-Tenant-ID`, actor identity, and contract version;
- timeouts are explicit; retries apply only to safe or idempotent operations;
- no module reads or writes another module's tables.

### Asynchronous

Use events when multiple modules need a fact that already occurred:

- `contact.created.v1`;
- `lead.qualified.v1`;
- `opportunity.stage_changed.v1`;
- `proposal.approved.v1`;
- `campaign.activated.v1`;
- `outreach.message_sent.v1`;
- `meeting.completed.v1`;
- `document.published.v1`.

Events use a CloudEvents-compatible envelope and are documented through AsyncAPI.
Transactional outbox and consumer inbox tables guarantee at-least-once delivery with
idempotent consumption.

### Durable workflows

Use workflows for stateful processes with waiting, retry, approval, or compensation:

- lead routing and SLA escalation;
- proposal review and signature;
- campaign approval and scheduled activation;
- outreach sequences;
- customer onboarding;
- renewal and expansion;
- connector backfill;
- data export and deletion;
- replay and recovery.

## 6. Module interaction

```text
Social Publishing -> Campaign Management -> Lead Management
                                             |
Contact Management --------------------------+
       |                                     v
       +----------------------------> Opportunity Management
Calendar + Meetings ------------------------> |
                                              v
Document Management ----------------> Proposal Management

Contact / Lead / Opportunity / Campaign / Proposal -> Analytics
Knowledge -> AI Assistant -> recommendations or drafts only
```

### Workspace operating model

The 11 operator workspaces compose capability-owned projections around decisions,
signals, queues, evidence, and permitted commands. They do not own transactional data.

```text
Role and tenant context
  -> workspace composition manifest
  -> authorized signals, queues, panels and record projections
  -> command passes backend policy and approval checks
  -> owning capability or durable workflow executes
  -> event, audit receipt and refreshed projection return to the workspace
```

Executive, Sales, CRM, Campaign, Outreach, Marketing, Knowledge, Partner, University,
Government, and Operations workspaces use this same contract. Each defines its users,
decisions, KPIs, queues, panels, commands, AI authority limits, permissions, degraded
states, and extension points in `docs/04_WORKSPACE_ARCHITECTURE.md`.

## 7. Request and approval flow

```text
1. User submits a high-impact command.
2. Workspace sends tenant, trace, contract version and idempotency key.
3. Gateway authenticates the actor and binds tenant context.
4. Policy checks role, purpose, consent and data classification.
5. Workflow requests approval when required.
6. Approved command validates current domain state and version.
7. Domain state and outbox event commit atomically.
8. Event is published.
9. Evidence stores actor, approval, input/output hashes and outcome.

Pending approval -> return 202 with workflow status.
Rejected request -> return structured 403/409 and preserve rejection evidence.
```

## 8. Tenant isolation

Three isolation tiers use the same application contracts:

| Tier | Data model | Runtime | Intended use |
|---|---|---|---|
| Shared | shared database, mandatory `tenant_id`, row-level policies, tenant-scoped encryption keys | shared application pool | standard SaaS |
| Dedicated data | database or schema per tenant, dedicated object prefix and keys | shared or dedicated workers | regulated enterprise |
| Dedicated cell | dedicated namespace/cluster, database, broker topics, keys, and observability partition | fully isolated | government, sovereign, large enterprise |

Every tenant-scoped access is checked at:

1. identity token claims;
2. gateway policy;
3. application repository boundary;
4. database row or schema policy;
5. object storage prefix policy;
6. event topic and consumer authorization;
7. observability and export filters.

## 9. Capability packaging

Every attachable module supplies a signed capability manifest:

- capability ID and semantic version;
- required platform contract version;
- owned aggregates and data classifications;
- REST APIs and events;
- permissions and approval actions;
- workflow definitions;
- UI navigation and workspace slots;
- configuration and secrets declarations;
- health and readiness probes;
- migrations and rollback policy;
- dependencies and compatibility range;
- evidence and audit obligations.

Lifecycle:

```text
Discovered
   -> Validated
      -> Rejected
      -> Awaiting approval
         -> Enabled
            -> Degraded -> Enabled
            -> Draining -> Disabled
                              -> Enabled
                              -> Uninstalled
```

The registry rejects unsigned packages, incompatible contracts, undeclared permissions,
schema collisions, missing health checks, or migrations without rollback/forward-fix
instructions.

## 10. Data architecture

### System of record

PostgreSQL owns transactional domain state. Each bounded context has its own schema and
repository layer. Cross-context joins are prohibited in command paths. Read models may
combine events into workspace projections.

### Supporting stores

- Redis: short-lived cache, distributed rate limits, locks, and ephemeral sessions.
- Object storage: documents, media, exports, evidence bundles, and immutable audit
  archives.
- Search: full-text customer, document, conversation, and knowledge retrieval.
- Event broker: domain facts, connector events, and projection updates.
- Warehouse/lakehouse: historical analytics and BI, populated through CDC/events.

### Canonical commercial entities

`Tenant`, `Organization`, `Account`, `Contact`, `Consent`, `Lead`, `Opportunity`,
`Proposal`, `Campaign`, `Audience`, `ContentAsset`, `Interaction`, `Meeting`, `Task`,
`Document`, `WorkflowInstance`, `Approval`, `ConnectorAccount`, and `EvidenceRecord`.

## 11. Security and authority

- OIDC/OAuth 2.1 federation for workforce and customer identities.
- RBAC for job function plus ABAC for tenant, region, data classification, relationship,
  purpose, and record ownership.
- Policy-as-code for high-impact actions.
- Step-up authentication for exports, connector grants, irreversible actions, and
  administrative changes.
- Envelope encryption with tenant-aware key policies.
- Secret references only; secrets never appear in manifests or logs.
- Consent and channel-preference checks before outbound communication.
- Immutable security and commercial audit records with retention controls.
- AI prompts and retrieved context are classified, minimized, and policy filtered.

AI may not autonomously:

- approve discounts or proposals;
- publish external content;
- send bulk outreach;
- change opportunity financials;
- export regulated data;
- install plugins;
- alter policies;
- release government or enterprise records.

## 12. Runtime reliability

Target service levels by criticality:

| Surface | Initial target |
|---|---|
| Core read APIs | 99.9% monthly availability |
| Core command APIs | 99.9% monthly availability |
| Workflow and approvals | 99.95% durable acceptance |
| Connector synchronization | measured by freshness SLO per connector |
| Analytics projections | 15-minute standard freshness; configurable |
| Audit/evidence capture | no acknowledged mutation without durable audit intent |

Reliability controls:

- multi-zone application and database deployment where supported;
- stateless API horizontal scaling;
- bounded worker pools and backpressure;
- circuit breakers and connector-specific concurrency limits;
- exponential backoff with jitter;
- dead-letter queues and operator replay;
- idempotent commands, webhook receipts, and event consumers;
- point-in-time database recovery;
- immutable object versioning;
- tested restore and regional recovery runbooks.

## 13. Deployment profiles

```text
One contract-compatible platform build
   |
   +-- Shared SaaS -------- managed regional services
   +-- Enterprise -------- dedicated data, keys, network and SSO
   +-- Government -------- sovereign identity, residency and enhanced audit
   +-- On-premises ------- customer Kubernetes/OpenShift and local services
   +-- Hybrid ------------ cloud control plane plus local data/connectors
   +-- Air-gapped -------- local identity, offline registry and signed updates
```

## 14. Technology baseline

| Concern | Recommendation |
|---|---|
| Web/workspaces | React + Next.js + TypeScript |
| Backend | Python FastAPI for platform APIs; Go for high-throughput connectors if required |
| Transactional store | PostgreSQL |
| Cache | Redis |
| Workflow | Temporal |
| Events | Kafka-compatible broker; Redpanda is a simpler operational alternative |
| API contracts | OpenAPI 3.1 initially; AsyncAPI 3.x for events; CloudEvents envelope |
| Identity | Existing BHIV Identity Service or Keycloak-compatible OIDC provider |
| Authorization | application RBAC/ABAC plus OPA-compatible policy decisions |
| Object storage | S3-compatible API |
| Search | OpenSearch; add vector indexing only for proven retrieval needs |
| Observability | OpenTelemetry + Prometheus + Grafana + log backend |
| Feature flags | OpenFeature API with environment-appropriate provider |
| Deployment | Containers + Kubernetes; Compose for local developer profile |
| Secrets | managed secret store or Vault-compatible service |
| Infrastructure | Terraform/OpenTofu plus Helm/Kustomize |

## 15. Delivery roadmap

### Foundation

- tenant, identity, authorization, policy, audit, evidence, contracts;
- workspace shell and capability registry;
- PostgreSQL schemas, outbox, event envelope, observability;
- connector framework and secrets boundary.

### Commercial core

- accounts, contacts, consent, leads, opportunities, activities;
- CRM and sales workspaces;
- email and calendar connectors;
- analytics read models.

### Campaign and content

- campaigns, audiences, social publishing, documents, approvals;
- marketing, outreach, and knowledge workspaces;
- WhatsApp and social connectors subject to app approval.

### Ecosystem convergence

- SETU host adapter;
- Artha, Sampada, Niyantran, Logistics ports;
- SHAKTI governance, evidence, replay, and Parikshak readiness flows;
- dedicated and air-gapped deployment profiles.

## 16. Architecture acceptance criteria

The architecture is ready to move into solution design when:

- owners approve bounded contexts and canonical entity ownership;
- SETU embedding and identity contracts are confirmed;
- tenant isolation tiers and data residency are selected;
- approval taxonomy is agreed;
- the first connector list and synchronization SLAs are prioritized;
- SLO, RPO, and RTO targets are approved;
- event and API compatibility rules are adopted;
- plugin signing and review authority are assigned;
- AI action boundaries and evidence obligations are approved;
- a thin vertical slice proves Contact -> Lead -> Opportunity -> Proposal with one
  external connector, one approval, one event projection, and one replayable audit trail.
