# 2. Overall System Architecture

## 2.1 Architecture objective

The platform must support:

- a standalone multi-tenant SaaS product;
- an embedded SETU ERP module;
- attachable BHIV/TANTRA capabilities;
- enterprise, government, on-premises, hybrid, and air-gapped deployment;
- modular growth without forcing every logical module into a microservice.

The recommended starting architecture is a **modular monolith with separate platform
runtimes**:

```text
Deployment unit 1: Workspace Web and BFF
Deployment unit 2: Commercial Core API
Deployment unit 3: Workflow workers
Deployment unit 4: Connector workers and webhook gateway
Deployment unit 5: Notification workers
Deployment unit 6: Analytics and projection pipelines
Deployment unit 7: Observability collectors

Shared managed or self-hosted services:
PostgreSQL | Redis | Event Broker | Object Storage | Search | Workflow Service
Identity | Policy | Secrets/KMS | Audit/Evidence | Observability Backend
```

The Commercial Core initially contains multiple bounded modules in one deployable
process. Module boundaries are enforced by:

- separate packages and application interfaces;
- separate database schemas or repositories;
- no cross-module table writes;
- versioned command, query, and event contracts;
- ownership and dependency tests;
- independent feature/capability enablement;
- module-specific metrics and health.

This gives the first release strong consistency and operational simplicity while keeping
future service extraction possible.

## 2.2 Architecture principles

1. **One owner for every business fact.** Other modules use APIs or events.
2. **Commands enter through the owning module.** No shared generic mutation API.
3. **Reads may be composed; writes may not.** The BFF and read models can combine data.
4. **Transactions stop at one source of truth.** Cross-module processes use workflows.
5. **External side effects happen after commit.** Connectors never run inside a domain
   database transaction.
6. **Durable waiting belongs to the workflow engine.** Request threads do not wait for
   approvals, schedules, or long provider operations.
7. **Authentication proves identity; authorization grants action.** They remain separate.
8. **Cache accelerates; it never decides truth.**
9. **Audit explains business and authority changes; observability explains runtime
   behavior.**
10. **Tenant, trace, contract, and actor context propagate across every layer.**
11. **AI output is untrusted input.** It re-enters through normal domain commands.
12. **Failures are explicit states.** Retry, block, degrade, reconcile, or escalate.

---

# 3. Layer Map

## 3.1 Required layer summary

| Layer | Primary responsibility | State owned | Main interfaces | Communication | Must not own |
|---|---|---|---|---|---|
| Frontend | operator experience and workspace composition | local UI/session state only | browser routes, BFF calls, live-update channels | HTTPS, SSE/WebSocket | domain rules, credentials, direct storage access |
| Backend | business invariants and use cases | canonical domain aggregates through repositories | commands, queries, domain events | in-process ports, REST, events | provider-specific integration logic |
| API Layer | protected platform entry and contract boundary | idempotency and request metadata, not business truth | public/internal APIs, BFF, webhooks, bulk endpoints | HTTPS/JSON, multipart, signed webhook requests | long-running orchestration, hidden business decisions |
| Workflow Engine | durable coordination, waits, retries, compensation and approvals | workflow execution history | workflow start/signal/query, task queues | workflow protocol, domain APIs/events | canonical customer or commercial records |
| Integration Layer | external system adaptation and synchronization | connector account, mapping, cursor, receipt, sync state | connector ports, webhook gateway, file exchange | REST, webhooks, events, files, CDC | domain truth or policy authority |
| Authentication | prove human/workload identity and session assurance | identity links, sessions, authenticators, grants | OIDC/OAuth, token exchange, workload identity | redirects, token endpoints, mTLS | business permission decisions |
| Authorization | decide whether an actor may perform an action on a resource | roles, attributes, policies, grants, decision receipts | policy decision and enforcement interfaces | local check, policy API, signed policy bundle | authentication, business state mutation |
| Notification Layer | deliver transactional messages and work notifications | delivery request, attempt, receipt, suppression state | notification command, inbox APIs, channel adapters | events, workflow tasks, provider APIs | consent truth, business workflow truth |
| Storage | durable system-of-record and artifact persistence | domain data, objects, event data, search indexes, analytics data | repositories and storage ports | SQL, object API, broker protocol, search API | cross-domain direct writes |
| Caching | reduce read latency and protect dependencies | disposable derived data | cache get/set/invalidate, rate counters | Redis protocol or local memory | source-of-truth data or authorization grants |
| Audit Logs | immutable explanation of governed actions and access | append-only business/security audit and evidence references | audit intent/receipt API, archive query | synchronous intent plus durable stream/archive | debug telemetry, editable operational logs |
| Observability | measure runtime health, performance and failure | telemetry and SLO state | traces, metrics, logs, profiles, alerts | OpenTelemetry and monitoring protocols | business approval or audit authority |

## 3.2 Overall communication shape

```text
User / SETU / Partner / BHIV Host
                 |
                 v
          Frontend / BFF
                 |
                 v
        API Gateway and API Layer
          |               |
          v               v
 Authentication      Authorization
          \               /
           +-------------+
                 |
                 v
          Backend Modules
        /       |        \
       v        v         v
  Storage   Event Bus   Workflow Engine
              |              |
              v              v
       Read models      Worker activities
              \              /
               v            v
               Integration Layer
                       |
                       v
               External Systems

Backend / Workflow / Integration
        +--> Notification Layer
        +--> Audit Logs and Evidence
        +--> Observability
```

---

# 4. Frontend Layer

## 4.1 Purpose

The Frontend Layer provides operator workspaces, record views, task queues, approvals,
analytics, command entry, and contextual AI assistance across standalone, SETU, and BHIV
hosts.

## 4.2 Components

| Component | Responsibility |
|---|---|
| Workspace shell | navigation, tenant context, active workspace, global search, notifications |
| Design system | accessible components, tokens, layout, charts, forms, status patterns |
| Capability router | loads enabled routes, panels, actions, and navigation from manifests |
| BFF client | uses workspace-specific APIs rather than calling many backend modules directly |
| Command UI | collects intent, validates basic shape, displays approval and workflow state |
| Read-model UI | displays purpose-built projections, not raw database representations |
| AI panel | sends authorized context and requests to the Commercial AI Gateway |
| Live-update client | receives workflow, task, alert, and projection updates |
| Offline/local state | drafts, preferences, temporary form state, approved offline queues where required |

## 4.3 Inputs and outputs

| Inputs | Outputs |
|---|---|
| authenticated session, tenant context, capability manifest, BFF responses, live events | commands, queries, upload streams, workflow signals, local telemetry |

## 4.4 Communication

- Browser to BFF/API: HTTPS with JSON or multipart upload.
- Authentication: OIDC authorization code flow with PKCE.
- Live updates: SSE by default; WebSocket only for bidirectional or high-frequency cases.
- Trace context: browser creates or forwards W3C trace context.
- Tenant context: selected tenant/business unit must match token grants.
- Concurrency: updates include `If-Match` or entity version.
- Mutations: include `Idempotency-Key` when user retries could duplicate work.

## 4.5 Security and boundaries

- No secrets or provider credentials in browser storage.
- No direct database, object store, broker, or connector access.
- Client validation improves usability; server validation remains authoritative.
- Authorization controls hide unavailable actions but the backend rechecks every action.
- Sensitive data is masked by response policy, not only CSS.
- AI suggestions are displayed as suggestions until a normal command is submitted.

## 4.6 Failure and scaling behavior

| Failure | Frontend behavior |
|---|---|
| BFF unavailable | show retryable outage state; preserve safe drafts |
| workflow pending | show durable status and allow later return |
| stale entity version | refresh record and present conflict |
| live channel disconnected | fall back to polling with freshness indicator |
| capability disabled | remove entry points while preserving historical links as read-only |
| partial read failure | render available panels and identify stale/unavailable panels |

Frontend scales through CDN/static delivery, browser execution, and horizontally scaled
BFF instances.

## 4.7 Must not own

- canonical business records;
- authorization truth;
- long-running workflow state;
- integration credentials;
- audit evidence;
- hidden business scoring.

---

# 5. Backend Layer

## 5.1 Purpose

The Backend Layer owns domain rules, application use cases, transactional changes,
repositories, domain events, and business-facing query services.

## 5.2 Internal structure

```text
API adapter
   -> application command/query handler
      -> domain aggregate and policy enforcement point
         -> repository / owned schema
         -> outbox event
         -> audit intent
```

Each module contains:

- domain entities and value objects;
- aggregate invariants;
- commands and queries;
- application services;
- repository interfaces;
- domain events;
- external ports;
- module-specific tests.

## 5.3 Inputs and outputs

| Inputs | Outputs |
|---|---|
| validated commands, queries, events, workflow activities, actor/tenant/policy context | command receipts, query projections, domain events, workflow requests, audit intents |

## 5.4 Communication

- Inside the modular monolith: typed in-process application interfaces.
- Between deployment units: versioned REST APIs or events.
- Immediate validation: synchronous call only when the caller cannot continue safely
  without the answer.
- State propagation: domain event after the transaction commits.
- Cross-module multi-step change: durable workflow.
- Data access: repository for the owning module only.

## 5.5 Transaction boundary

A backend command transaction may atomically change:

1. one module's owned aggregate data;
2. its outbox event records;
3. its idempotency/command receipt;
4. its durable audit intent reference.

It must not:

- update another module's tables;
- call an external provider;
- wait for human approval;
- publish to the broker before commit;
- rely on a cache write for correctness.

## 5.6 Security and boundaries

- Reconstruct tenant and actor context from trusted middleware, not request payload alone.
- Apply record-level and action-level authorization before state change.
- Apply consent, privacy, financial, legal, or governance rules where the domain requires.
- Validate entity version to prevent lost updates.
- Treat all event and AI inputs as untrusted.

## 5.7 Failure and scaling behavior

| Failure | Backend response |
|---|---|
| validation failure | `422` with stable error codes |
| unauthorized action | `403` with policy reference where safe |
| state/version conflict | `409`; client refreshes or workflow compensates |
| dependency needed for immediate validation unavailable | fail closed or return explicit degraded result |
| database transient error | rollback; safe retry through idempotency key |
| outbox publisher unavailable | command remains committed; event publishes later |

Backend APIs are stateless and scale horizontally. Extract a module only after its
contract, data ownership, SLO, and operational ownership are mature.

## 5.8 Must not own

- user-interface composition;
- provider SDK details;
- authentication sessions;
- generic workflow execution history;
- central telemetry storage.

---

# 6. API Layer

## 6.1 Purpose

The API Layer is the controlled entry boundary for browser, SETU, BHIV, partner,
integration, and administrative traffic.

## 6.2 Components

| Component | Responsibility |
|---|---|
| Edge gateway/WAF | TLS termination, routing, threat controls, request limits |
| Workspace BFF | compose workspace reads and simplify client interaction |
| Capability APIs | command and query endpoints owned by domain modules |
| Partner/public API | externally supported contracts, quotas, credentials, support policy |
| Webhook gateway | signature verification, receipt persistence, deduplication |
| Bulk import/export | asynchronous file intake, validation, job tracking, governed export |
| Schema validation | request/response validation against versioned OpenAPI contracts |
| Idempotency service | prevent duplicate mutation execution |

## 6.3 Contract conventions

Required mutation context:

```text
Authorization: Bearer <token>
traceparent: <W3C trace context>
X-Tenant-ID: <authorized tenant>
X-Contract-Version: <semantic version>
Idempotency-Key: <stable caller key>
If-Match: <entity version, when updating>
```

Response conventions:

| Status | Meaning |
|---|---|
| `200/201` | completed synchronously |
| `202` | durable workflow accepted or awaiting approval |
| `400` | malformed request |
| `401` | authentication required or invalid |
| `403` | actor/policy not authorized |
| `404` | not found or not visible in scope |
| `409` | duplicate, state, version, or idempotency conflict |
| `422` | business validation failure |
| `429` | quota/rate limit |
| `503` | capability/dependency unavailable |

## 6.4 Communication

- Client APIs: HTTPS/JSON; uploads use multipart or pre-signed object upload.
- Internal APIs: HTTPS/JSON or in-process port; no unversioned private shortcuts.
- Webhooks: HTTPS with provider signature and delivery ID.
- Bulk jobs: upload -> durable job -> status endpoint -> governed result download.
- API to workflow: start/signal/query; return workflow receipt rather than keeping request
  open.

## 6.5 Reliability controls

- explicit maximum request/body sizes;
- timeouts shorter than upstream timeouts;
- retries only for safe/idempotent requests;
- circuit breakers for dependencies;
- rate limits by tenant, user, client, and operation;
- idempotency record retained for the documented window;
- pagination and bounded filters;
- no unbounded synchronous export.

## 6.6 Must not own

- canonical domain state;
- cross-step workflow truth;
- external synchronization cursors;
- business authorization hidden in gateway routes.

---

# 7. Workflow Engine

## 7.1 Purpose

The Workflow Engine coordinates durable business processes that include waiting,
approval, schedule, retry, timeout, external activity, or compensation.

## 7.2 Workflow examples

- lead assignment and SLA escalation;
- campaign approval and scheduled activation;
- proposal review, finance/legal approval, delivery, and signature;
- customer onboarding;
- renewal;
- data export/deletion request;
- connector authorization and historical backfill;
- notification escalation;
- replay and recovery.

## 7.3 State owned

- workflow definition and version;
- workflow instance and execution history;
- timers and deadlines;
- activity attempts and heartbeats;
- human-task references;
- compensation status;
- workflow-visible input/output references.

The workflow stores references or compact state, not full canonical domain records.

## 7.4 Communication

```text
Backend command
   -> start workflow with stable workflow ID
   -> workflow schedules activity
   -> worker calls owning domain API or connector port
   -> activity returns durable receipt
   -> workflow waits, retries, compensates or completes
   -> workflow emits status event
```

Inputs:

- start request;
- external signals;
- human approval decision;
- timer;
- activity result;
- domain event where correlation is explicit.

Outputs:

- domain commands;
- connector activities;
- notification commands;
- approval tasks;
- workflow status;
- evidence references.

## 7.5 Determinism and versioning

- Workflow code must be replay-safe.
- Non-deterministic work occurs in activities.
- Workflow definitions are versioned; in-flight instances remain compatible.
- Same external command uses a stable workflow ID to prevent duplicate processes.
- Activity calls carry idempotency keys.

## 7.6 Failure behavior

| Failure | Workflow behavior |
|---|---|
| worker crash | task is redelivered after heartbeat/lease timeout |
| transient provider outage | retry with bounded exponential backoff |
| business rejection | record terminal or review-required state; do not retry unchanged |
| approval timeout | escalate, expire, or compensate by policy |
| unknown remote result | reconcile provider state before repeating |
| incompatible workflow version | halt safely and require migration/compatibility handler |
| permanent dependency outage | expose degraded/stalled state and alert owner |

## 7.7 Must not own

- customer/account/opportunity/campaign source-of-truth data;
- permission grants;
- provider credentials;
- analytical metric definitions.

---

# 8. Integration Layer

## 8.1 Purpose

The Integration Layer isolates domain modules from SETU, Artha, Sampada, Niyantran,
Logistics, productivity suites, social networks, messaging, voice, knowledge, and other
external systems.

## 8.2 Components

| Component | Responsibility |
|---|---|
| Connector registry | provider, version, supported operations, health and configuration schema |
| Connector account | tenant-specific authorization, scopes, secret references, state |
| Anti-corruption adapter | map external terminology and payloads to platform contracts |
| Connector workers | execute provider calls outside domain transactions |
| Webhook gateway/inbox | verify, persist, deduplicate, order and route inbound events |
| Sync engine | incremental/full synchronization, checkpoint and backfill |
| Mapping service | field, enum, identity and ownership mapping |
| Reconciliation service | compare local references and remote state; resolve unknown outcomes |
| Egress control | allowlists, mTLS, quotas, payload filtering, proxying |
| Dead-letter/review queue | preserve failures requiring correction or human decision |

## 8.3 Communication

Outbound:

```text
Backend transaction
   -> outbox event
   -> event broker
   -> durable connector workflow
   -> connector worker
   -> egress policy and provider API
   -> provider receipt
   -> domain status command/event
   -> audit and evidence
```

Inbound:

```text
Provider webhook
   -> signature and timestamp validation
   -> durable webhook receipt
   -> delivery-ID deduplication
   -> contract mapping
   -> event broker
   -> owning domain command or read-model update
```

Bulk/offline:

```text
Signed file package
   -> malware and integrity scan
   -> schema validation
   -> staged import
   -> review/approval where required
   -> idempotent processing
   -> reconciliation report
```

## 8.4 Failure and consistency

- Delivery is at least once; consumers are idempotent.
- Provider ordering is trusted only when version/sequence is present.
- Unknown remote outcome is reconciled before retry.
- Invalid mappings do not retry unchanged; they enter review.
- Authorization revocation suspends the connector while preserving backlog.
- Rate-limit response controls worker concurrency and retry timing.
- Synchronization exposes freshness rather than pretending data is current.

## 8.5 Must not own

- canonical account, lead, opportunity, proposal, campaign, or consent truth;
- business approval authority;
- user passwords or raw secrets outside the secrets service.

---

# 9. Authentication Layer

## 9.1 Purpose

Authentication proves who or what is making a request and the assurance level of that
identity.

## 9.2 Identity types

| Identity | Mechanism |
|---|---|
| Workforce user | enterprise OIDC federation, MFA, conditional access |
| Customer/partner user | tenant-configured OIDC/social/portal identity where approved |
| SETU host user | OIDC token exchange or trusted host federation |
| Service/workload | workload identity, client credentials, mTLS |
| Connector grant | OAuth authorization grant stored as secret reference |
| Support operator | privileged identity plus time-bound approved impersonation |

## 9.3 Communication

Browser:

```text
Browser -> Identity Provider -> authorization code + PKCE
        -> BFF/session -> short-lived platform token
```

Service:

```text
Workload -> workload identity or client credential
         -> short-lived access token
         -> internal API
```

SETU:

```text
SETU token -> token exchange
           -> CIOP token with mapped tenant, user and permitted audience
```

## 9.4 Token requirements

Tokens include or resolve:

- subject and identity type;
- tenant/organization grants;
- audience;
- authentication method and assurance;
- roles or group references;
- token expiry and issuer;
- delegation/impersonation context where applicable.

Tokens do not carry mutable business records or final record-level authorization.

## 9.5 Failure behavior

- Invalid/expired token -> `401`.
- Valid identity without permission -> authorization returns `403`.
- Identity provider unavailable -> existing short-lived sessions may continue by policy;
  new login/token exchange fails explicitly.
- Revoked connector grant -> connector suspended and admin notified.
- Step-up required -> return challenge rather than silently denying.

## 9.6 Must not own

- opportunity ownership;
- consent;
- approval decisions;
- tenant feature enablement;
- business role semantics beyond identity claims.

---

# 10. Authorization Layer

## 10.1 Purpose

Authorization decides whether an authenticated actor may perform a specific action on a
specific resource under the current tenant, purpose, relationship, data classification,
and business state.

## 10.2 Decision model

The platform combines:

- RBAC: job function and administrative role;
- ABAC: tenant, region, business unit, purpose, data classification, ownership;
- ReBAC: relationship to account, team, partner, customer, or record;
- consent/privacy rules;
- feature/capability grants;
- financial/legal/brand thresholds;
- step-up authentication requirements;
- explicit human approvals for governed actions.

## 10.3 Communication

```text
API/backend enforcement point
   -> build decision request:
      actor + action + resource + tenant + purpose + attributes + state
   -> policy decision point
   -> allow / deny / require step-up / require approval
   -> decision reference added to audit/evidence
```

Low-latency policy may use a local engine with signed policy bundles. Dynamic decisions
may call a policy service. The enforcement point remains in the API/backend layer.

## 10.4 Decision response

```json
{
  "decision": "REQUIRE_APPROVAL",
  "policy_version": "commercial-policy/1.4.0",
  "decision_id": "policy_...",
  "obligations": [
    "mask:contact.personal_email",
    "approval-role:finance_approver"
  ]
}
```

## 10.5 Cache policy

- Cache only signed policy bundles or short-lived decisions with complete cache keys.
- Cache key includes actor, tenant, action, resource class/id, purpose, relevant
  attributes, and policy version.
- Revocation-sensitive and high-impact decisions are not broadly cached.
- Missing policy context defaults deny.

## 10.6 Failure behavior

| Failure | Behavior |
|---|---|
| policy service unavailable | use valid signed local bundle where permitted; otherwise fail closed |
| missing tenant/resource context | deny |
| stale policy version | refresh; block high-impact action if freshness cannot be proven |
| approval required | create workflow task; do not mutate final state |
| contradictory grants | deny and alert policy owner |

## 10.7 Must not own

- authentication credentials;
- business aggregate state;
- human approval itself;
- UI-only action visibility as the sole enforcement.

---

# 11. Notification Layer

## 11.1 Purpose

The Notification Layer delivers transactional and operational communication through
in-app inbox, email, WhatsApp/SMS, push, voice, and webhooks.

It is distinct from marketing/outreach:

- Notification: system or workflow communication about an existing event/task.
- Outreach/Campaign: commercial engagement with audience/sequence strategy.

## 11.2 Components

| Component | Responsibility |
|---|---|
| Notification command API | accept delivery intent and business reference |
| Template registry | versioned, localized, approved templates |
| Preference/consent adapter | query channel eligibility from the owning module |
| Router | select allowed channel and provider |
| Channel workers | provider-specific execution |
| In-app inbox | durable user notifications, unread/read/archive state |
| Digest service | batch eligible notifications by policy |
| Receipt processor | delivery, bounce, failure, read/acknowledgement |
| Suppression service | enforce opt-out, bounce, complaint and administrative blocks |

## 11.3 Communication

```text
Domain event or workflow
   -> notification command
   -> resolve recipient and template version
   -> check authorization, preference and channel eligibility
   -> route to in-app or provider worker
   -> store delivery receipt
   -> publish delivery status
```

## 11.4 Reliability and failure behavior

- Notification requests are durable and idempotent.
- Provider delivery is asynchronous.
- Retry only retryable provider failures.
- Permanent bounce or complaint updates suppression through the proper owning contract.
- Provider outage may fall back to another allowed channel by policy.
- Critical operational alerts can escalate through a channel sequence.
- Business transaction success does not depend on email provider success unless the
  workflow explicitly requires confirmed delivery.

## 11.5 Must not own

- contact consent source of truth;
- campaign strategy;
- workflow state;
- provider credentials in message payloads.

---

# 12. Storage Layer

## 12.1 Purpose

The Storage Layer provides durable, encrypted, tenant-aware persistence through
purpose-specific stores.

## 12.2 Storage portfolio

| Store | Purpose | Source of truth? | Consistency |
|---|---|---:|---|
| PostgreSQL | domain aggregates, configuration, idempotency, outbox/inbox metadata | yes for owned transactional data | strong transaction consistency |
| Object storage | documents, media, exports, evidence artifacts, backups | yes for immutable artifact bytes | read-after-write per provider/profile |
| Event broker | domain facts, integration events, projection streams | durable transport/history, not sole business truth by default | ordered within documented partition |
| Search index | full-text/faceted/semantic discovery | no | eventually consistent |
| Warehouse/lakehouse | historical analytics and governed data products | analytical truth by metric/version | eventually consistent/batch or stream |
| Workflow persistence | execution history, timers, activity state | yes for workflow execution | durable workflow consistency |
| Audit archive | append-only governed action history | yes for audit/evidence | append-only |
| Backup store | database/object/config recovery material | recovery copy | point-in-time/versioned |

## 12.3 PostgreSQL ownership

- Each domain module owns a schema or repository namespace.
- Every tenant-owned row includes tenant context or resides in a tenant-isolated
  database/schema.
- Row-level policy is defense in depth.
- Cross-module writes are prohibited.
- Command transaction writes aggregate + outbox + idempotency receipt atomically.
- Schema changes use expand/migrate/contract.

## 12.4 Object storage

- Objects use tenant and classification-aware prefixes.
- Database stores metadata and object reference, not arbitrary local paths.
- Uploads use time-limited signed URLs where appropriate.
- Malware/DLP scanning gates publication and download.
- Versioning, retention, legal hold, and lifecycle rules follow record policy.
- Evidence artifacts use hashes and immutable retention where required.

## 12.5 Event broker

- Topic naming includes domain and event version.
- Partition key documents ordering scope.
- Producers use transactional outbox.
- Consumers use inbox/deduplication and idempotent handlers.
- Dead-letter queues preserve payload reference, error, attempts, and trace.
- Sensitive payloads use minimal fields or protected references.

## 12.6 Search and analytics

Search:

- populated asynchronously from owned module events;
- always applies tenant and authorization filter;
- can be rebuilt;
- never accepts direct business mutation.

Analytics:

- consumes events/CDC into governed data products;
- metrics carry owner, definition, version, grain, source and freshness;
- workspace analytics read projections/warehouse, not unrestricted operational joins.

## 12.7 Failure and recovery

| Failure | Behavior |
|---|---|
| transactional database unavailable | reject writes; do not acknowledge mutation |
| object store unavailable | defer artifact workflow or fail required upload explicitly |
| broker unavailable | outbox retains events until publisher recovers |
| search unavailable | degrade search; direct authorized record lookup remains possible |
| warehouse stale | show freshness and avoid presenting stale data as current |
| corrupt projection | rebuild from source events/tables |
| backup restore mismatch | block recovery completion and investigate |

## 12.8 Must not own

- shared ungoverned cross-domain tables;
- hidden host filesystem state;
- business logic inside database triggers beyond integrity/immutability controls.

---

# 13. Caching Layer

## 13.1 Purpose

Caching improves latency, availability under load, and dependency protection without
becoming a source of truth.

## 13.2 Cache types

| Cache | Examples | Strategy |
|---|---|---|
| browser/CDN | static assets, public immutable metadata | versioned asset URLs |
| BFF response | workspace projections, reference lists | short TTL, tenant/user-aware key |
| application read | account summary, catalog reference | cache-aside with event invalidation |
| authorization | signed policy bundle, narrow decision | policy-versioned, short-lived |
| rate/quota | API and provider counters | atomic counters with bounded window |
| session/token metadata | server session, token introspection | short TTL, revocation-aware |
| feature/config | feature flags, tenant config | versioned and push invalidated |
| distributed coordination | short locks, leases | bounded expiry; not business truth |

## 13.3 Cache key requirements

Keys include all context that changes the result:

```text
environment
tenant
actor or authorization scope where required
resource type and ID
query/filter version
locale
data classification/purpose where applicable
schema or policy version
```

## 13.4 Communication and invalidation

- Cache-aside: read cache -> miss -> source -> populate.
- Write-through is avoided for canonical domain truth.
- Domain events invalidate or refresh known projections.
- TTL protects against missed invalidation.
- Stampede protection uses request coalescing or short lock.
- Negative caching is short-lived and authorization-aware.

## 13.5 Failure behavior

- Cache unavailable -> fall back to source with load shedding.
- Stale cache suspected -> bypass and refresh.
- Authorization cache context incomplete -> do not use.
- Distributed lock expires -> operation must still be idempotent.
- Cache flush -> performance degradation, not data loss.

## 13.6 Must not own

- final authorization grants;
- consent;
- workflow completion;
- unique business sequence without durable backing;
- only copy of user or business data.

---

# 14. Audit Logs and Evidence Layer

## 14.1 Purpose

Audit Logs explain who did what, to which business object, under which authority, with
what result. Evidence adds artifact integrity, lineage, replay, and approval references.

Audit is not the same as application logging.

| Audit/evidence | Operational log |
|---|---|
| governed business/security action | runtime diagnostic event |
| immutable and retention-controlled | searchable and retention-tiered |
| actor, authority, before/after reference | service, severity, message, stack |
| independent reviewer audience | engineering/operations audience |
| completion may be required for mutation acknowledgement | logging failure should not normally stop safe reads |

## 14.2 Events captured

- authentication and privileged access;
- authorization decision for high-impact action;
- account/contact merge;
- consent or privacy action;
- assignment/ownership change;
- stage, forecast, price, discount, proposal, contract and signature changes;
- campaign approval and publication;
- connector authorization and outbound provider action;
- export, deletion, legal hold and retention action;
- policy, configuration, capability and plugin change;
- AI recommendation application for governed actions;
- recovery, replay and readiness decision.

## 14.3 Audit record

```json
{
  "audit_id": "audit_...",
  "trace_id": "trace_...",
  "tenant_id": "tenant_...",
  "actor": {"id": "user_...", "type": "human"},
  "action": "proposal.send",
  "resource": {"type": "proposal", "id": "proposal_..."},
  "occurred_at": "2026-06-22T12:00:00Z",
  "contract_version": "1.0.0",
  "policy_decision_id": "policy_...",
  "approval_id": "approval_...",
  "input_hash": "sha256:...",
  "output_hash": "sha256:...",
  "outcome": "SUCCEEDED",
  "lineage_reference": "lineage_...",
  "replay_reference": "replay_..."
}
```

## 14.4 Communication

High-impact mutation:

```text
Backend validates command
   -> writes durable audit intent in same transaction or obtains durable audit receipt
   -> commits business state
   -> audit publisher writes append-only audit/evidence store
   -> evidence service registers artifacts and lineage
```

Read/access audit:

```text
Gateway/backend emits security access event
   -> durable audit stream
   -> searchable audit index + immutable archive
```

## 14.5 Integrity and privacy

- Append-only storage with tamper-evident hashes where required.
- Store hashes/references instead of full sensitive payload where possible.
- Audit access is itself audited.
- Tenant and jurisdiction retention policies apply.
- Clock source and sequence/ordering are documented.
- Corrections append a new record; they do not rewrite history.

## 14.6 Failure behavior

| Failure | Behavior |
|---|---|
| durable audit intent cannot be stored | block governed mutation |
| archival index unavailable | retain durable stream and catch up |
| evidence hash mismatch | block downstream governed handoff; investigate/replay |
| audit search unavailable | immutable archive remains authoritative |
| audit queue lag | alert against audit-lag SLO |

## 14.7 Must not own

- mutable operational dashboards;
- domain source-of-truth state;
- raw secrets;
- unbounded copies of sensitive request payloads.

---

# 15. Observability Layer

## 15.1 Purpose

Observability shows whether the platform is healthy, fast, available, correctly
integrated, and meeting service levels.

## 15.2 Signals

| Signal | Examples |
|---|---|
| Traces | browser -> gateway -> backend -> workflow -> connector |
| Metrics | request rate, error rate, latency, saturation, queue lag, freshness |
| Logs | structured runtime events with trace/service/error context |
| Profiles | CPU, memory and allocation behavior where supported |
| Synthetic checks | login, core read, command acceptance, connector canary |
| SLOs | availability, latency, durable acceptance, connector freshness, audit lag |
| Business runtime | lead-routing SLA, approval age, proposal send failures, campaign delay |

## 15.3 Required telemetry context

- service and version;
- environment, region and deployment profile;
- tenant partition or privacy-safe tenant reference;
- capability/module;
- trace and span ID;
- workflow and connector ID;
- contract/schema version;
- outcome and stable error code;
- dependency name and observed compatibility;
- data classification where permitted;
- AI model/operation where relevant.

## 15.4 Communication

```text
Frontend / Gateway / Backend / Workers / Connectors
   -> OpenTelemetry SDK or agent
   -> local/cluster collector
   -> sampling, redaction, enrichment and routing
   -> metrics, trace and log backends
   -> dashboards, SLO engine and alert manager
```

Trace context propagates through:

- HTTP headers;
- event envelope;
- workflow metadata;
- connector request metadata;
- audit/evidence reference.

## 15.5 Dependency observability

Behavioral dependency probes record:

- required/optional status;
- availability;
- health;
- observed version;
- compatibility;
- latency;
- last check and last success;
- failure count and detail.

A TCP connection alone is not considered sufficient health evidence.

## 15.6 Alerting

Page when:

- user-impacting SLO burn is high;
- data integrity or tenant isolation is at risk;
- governed audit/evidence capture is unavailable;
- queue/backlog indicates durable work will miss SLA;
- a critical dependency is incompatible;
- recovery or restore verification fails.

Ticket when:

- capacity trend needs action;
- non-critical connector freshness drifts;
- low-severity configuration or schema drift is detected.

Every alert links to:

- owner;
- runbook;
- dashboard;
- recent deployment/config change;
- representative trace;
- escalation route.

## 15.7 Failure behavior

- Telemetry backend outage must not crash business processing.
- Collectors buffer within bounded limits and shed low-priority telemetry first.
- Audit/evidence is not downgraded to ordinary telemetry.
- Missing telemetry raises observability health alerts.
- Sensitive fields are redacted before export.

## 15.8 Must not own

- business approval;
- canonical business record;
- audit authority;
- unrestricted tenant payloads.

---

# 16. How the Layers Communicate

## 16.1 Synchronous read flow

```text
1. Frontend sends query to BFF with token, tenant and trace.
2. API Layer authenticates and rate-limits request.
3. Authorization decides resource visibility and masking obligations.
4. BFF calls one or more backend query services or read models.
5. Backend checks cache.
6. Cache miss reads owned storage/projection.
7. BFF composes response.
8. Observability records latency and dependency spans.
9. Sensitive access is audited when policy requires.
```

Use for:

- record detail;
- lists and search;
- workspace projections;
- short calculations.

Do not use for:

- approvals;
- long exports;
- provider backfills;
- multi-step commercial processes.

## 16.2 Synchronous command flow

```text
1. Frontend sends versioned command and idempotency key.
2. API validates schema and establishes actor/tenant context.
3. Authentication proves identity.
4. Authorization returns allow, deny, step-up, or approval obligation.
5. Backend validates domain state and entity version.
6. Backend transaction writes aggregate + outbox + idempotency receipt + audit intent.
7. API returns completed receipt or starts workflow and returns 202.
8. Outbox publisher later publishes the domain event.
```

## 16.3 Domain event flow

```text
Backend transaction
   -> outbox row
   -> publisher
   -> event broker
   -> consumer inbox/deduplication
   -> read-model update, workflow signal, notification or integration job
```

Rules:

- at-least-once delivery;
- idempotent consumer;
- immutable event;
- ordering only within documented partition;
- event version and schema reference required;
- no consumer writes the producer's tables.

## 16.4 Durable workflow flow

```text
API/backend -> start workflow -> return workflow receipt
Workflow -> domain activity -> durable result
Workflow -> approval task -> wait
Approval -> signal workflow
Workflow -> connector activity -> provider receipt
Workflow -> notification command
Workflow -> completion event + evidence
```

## 16.5 External integration flow

```text
Domain event
   -> connector workflow
   -> connector worker
   -> external provider
   -> receipt/reconciliation
   -> domain status command

External webhook
   -> signed durable inbox
   -> mapping
   -> domain command or event
```

## 16.6 Notification flow

```text
Domain/workflow event
   -> notification request
   -> template + recipient + preference/consent check
   -> in-app or provider worker
   -> delivery receipt
   -> status event
```

## 16.7 Authentication and authorization flow

```text
Identity provider proves actor
   -> token/session
   -> gateway validates issuer, audience and expiry
   -> backend/policy builds action-resource decision
   -> allow / deny / step-up / approval obligation
   -> decision reference enters audit
```

## 16.8 Audit and observability flow

```text
Business/security action -> immutable audit/evidence path
Runtime execution        -> telemetry/observability path

Shared link: trace ID and action/resource reference
Different authority: audit proves action; telemetry diagnoses execution
```

---

# 17. Communication Contract

## 17.1 Context envelope

Every request, event, workflow, task, connector action, notification, and evidence record
propagates:

| Context | Purpose |
|---|---|
| tenant ID | isolation and policy |
| actor/workload ID | accountability |
| trace ID | end-to-end correlation |
| correlation ID | group related business work |
| causation ID | identify triggering command/event |
| contract/schema version | compatibility |
| idempotency key | duplicate protection |
| data classification/purpose | privacy and policy |
| policy/approval references | governed authority |

## 17.2 Protocol selection

| Need | Mechanism |
|---|---|
| immediate validation or targeted read | synchronous API/in-process port |
| fact already occurred | domain event |
| wait, retry, schedule, approval, compensation | workflow |
| external provider call | connector activity |
| live user status | SSE; WebSocket only when necessary |
| large upload/download | object storage signed URL plus job metadata |
| bulk or air-gapped exchange | signed file package |
| analytical history | event/CDC pipeline into warehouse |

## 17.3 Timeouts and retries

- Every network call has an explicit deadline.
- Caller timeout is longer than callee timeout only when the caller needs cleanup time.
- Retry only safe or idempotent operations.
- Use exponential backoff with jitter.
- Honor provider retry-after.
- Do not retry validation, authorization, or policy rejection unchanged.
- Unknown external side effect requires reconciliation before retry.

## 17.4 Consistency model

| Boundary | Consistency |
|---|---|
| inside one backend aggregate transaction | strong |
| aggregate plus outbox/audit intent | atomic |
| cross-module event propagation | eventual |
| workflow across modules/providers | durable, eventually convergent |
| search index | eventual |
| analytics | freshness-defined eventual |
| cache | disposable and potentially stale |
| audit/evidence | append-only durable |

---

# 18. Cross-Layer Failure Matrix

| Failed layer | User-visible effect | Platform response | Data safety |
|---|---|---|---|
| Frontend/CDN | UI unavailable or degraded | serve cached shell/static assets; retry BFF | no business data loss |
| BFF/API | commands/reads unavailable | remove unhealthy instance; scale/fail over | no acknowledged write without backend receipt |
| Backend | capability unavailable | fail request or hold workflow; circuit break | transaction rollback |
| Workflow | long-running work stalls | durable history resumes when workers/service recover | completed checkpoints retained |
| Integration | external sync/action delayed | retry, reconcile, expose stale/degraded state | domain truth remains local and receipts preserved |
| Authentication | new sessions fail | existing short sessions by policy; no anonymous fallback | identity boundary preserved |
| Authorization | protected action cannot be decided | valid local signed policy or fail closed | no unauthorized mutation |
| Notification | messages delayed/failed | retry, alternate allowed channel, surface delivery state | business state remains committed |
| PostgreSQL | writes unavailable | reject writes; fail over/restore | no false acknowledgement |
| Cache | latency/load increases | bypass, shed load, rebuild | no canonical data loss |
| Audit/evidence | governed mutations blocked | alert and recover durable audit path | no unproven high-impact mutation |
| Observability | reduced operational visibility | bounded buffering, alert health, preserve core processing | audit remains separate |

---

# 19. Trust Zones

| Zone | Components | Inbound trust | Main controls |
|---|---|---|---|
| Public edge | CDN, WAF, public API, webhook gateway | untrusted internet | TLS, DDoS/WAF, signature, rate and schema limits |
| User experience | browser, BFF | authenticated user device | OIDC, CSP, CSRF, session controls, response masking |
| Application | gateway, backend, workflow workers | authenticated workloads | workload identity, network policy, authorization |
| Integration | connector workers, egress proxy | provider and external payloads | secret isolation, allowlists, mapping, quotas, scanning |
| Data | database, broker, object, search, warehouse | application/service identities only | encryption, tenant policy, backup, private network |
| Management | admin, deployment, secrets, observability | privileged operators | MFA, PAM, approval, break-glass audit |
| AI | AI gateway, model/provider, retrieval | policy-filtered context | provider allowlist, minimization, tool scopes, evidence |

---

# 20. Service Extraction Rules

A logical module becomes an independent service only when a sustained need exists:

- distinct scaling or latency profile;
- stronger isolation or residency;
- independent team and release cadence;
- repeated shared-process failure impact;
- specialized technology/runtime;
- external consumers require separate lifecycle;
- data workload harms other modules.

Extraction prerequisites:

1. no cross-schema writes;
2. stable API and event contracts;
3. idempotent consumers;
4. independent data migration;
5. SLO, runbook, on-call, security and cost ownership;
6. rollback and compatibility plan.

---

# 21. SETU and BHIV Communication

## 21.1 SETU host

```text
SETU supplies:
tenant, user, locale, navigation, correlation and host context

CIOP supplies:
workspace route, capability descriptor, APIs, events and operational status

Communication:
OIDC token exchange + versioned APIs + signed events
```

SETU never writes CIOP tables directly. Shared master data uses an explicit
system-of-record and conflict policy.

## 21.2 BHIV/TANTRA services

| Service | CIOP communication |
|---|---|
| Agentic Fabric | AI Gateway invokes allowlisted tools with bounded scopes |
| Capability Fabric | reads signed capability manifests and lifecycle status |
| Identity Service | OIDC federation, service identity, token exchange |
| Governance Service | policy/authority request and decision receipt |
| Knowledge Service | scoped retrieval/publish contract |
| Voice Platform | connector workflow and receipt/webhook |
| Observability Platform | OpenTelemetry export |
| Replay Framework | workflow/event/evidence references for reconstruction |
| Evidence Service | evidence, lineage and artifact registration |

---

# 22. Phase 2 Acceptance Criteria

Phase 2 is complete when reviewers can identify:

- the exact responsibility and owner of every required layer;
- the state each layer owns and must not own;
- all synchronous, asynchronous, workflow, integration, notification, authentication,
  authorization, audit, and telemetry paths;
- transaction and consistency boundaries;
- tenant and trace propagation rules;
- retry, timeout, idempotency and reconciliation behavior;
- failure behavior for every layer;
- trust-zone controls;
- deployment-unit and service-extraction rationale;
- SETU and BHIV communication boundaries.

