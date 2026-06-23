# Phase 5 - Integration Architecture

## 1. Design objective

The integration architecture connects the Commercial Intelligence and Operations
Platform (CIOP) to enterprise systems, communication channels, social platforms,
productivity suites, developer tools, voice services, and governed knowledge sources.

Integrations are not direct database links. Each external system is isolated behind a
versioned anti-corruption adapter that translates provider data into canonical platform
commands, events, and projections.

The architecture is designed to:

1. preserve an explicit system of record for every synchronized field;
2. prevent duplicate or unauthorized external effects;
3. keep credentials and provider details outside domain modules;
4. support webhooks, incremental synchronization, reconciliation, and replay;
5. apply consent, policy, and approval before consequential outbound actions;
6. expose connector health, freshness, backlog, and evidence to operators;
7. degrade one connector without taking down unrelated platform capabilities.

## 2. Shared integration contract

Every connector declares the following contract.

| Contract area | Required definition |
|---|---|
| Identity | Connector ID, provider, version, tenant, owner, environment, and status |
| Purpose | Business outcomes enabled by the integration |
| Data flow | Inbound, outbound, or bidirectional objects, events, and commands |
| Ownership | System of record, allowed writers, merge policy, and deletion semantics |
| Authentication | Actor or workload identity, credential type, scopes, rotation, and revocation behavior |
| Authorization | Tenant, role, purpose, record, channel, and provider-scope enforcement |
| Approval | Connection grant and action-level approval requirements |
| Mapping | Canonical object mapping, provider identifiers, versions, and validation |
| Delivery | Webhook, pull, command, batch, or event mechanism with idempotency |
| Failure handling | Retry, circuit breaker, quarantine, reconciliation, compensation, and escalation |
| Observability | Health, latency, errors, rate limits, backlog, freshness, and last success |
| Evidence | Request, approval, payload hash, provider receipt, actor, and result |
| Data controls | Classification, minimization, retention, residency, and export policy |

### 2.1 Integration topology

```text
Outbound command
Domain transaction
  -> transactional outbox
  -> event bus
  -> durable integration workflow
  -> connector policy and rate limiter
  -> provider adapter
  -> external system
  -> provider receipt
  -> audit/evidence and domain status event

Inbound change
External system
  -> signed webhook or incremental pull
  -> durable inbox and duplicate detection
  -> schema validation and canonical mapping
  -> authorized domain command or read projection
  -> checkpoint, audit and reconciliation state
```

### 2.2 Connector account model

Provider credentials belong to a tenant-scoped connector account, never to a customer,
campaign, opportunity, or document record.

A connector account stores:

- tenant, provider, environment, and owning team;
- secret references, never plaintext secrets;
- granted scopes and the actor or administrator who granted them;
- provider account, organization, page, channel, repository, site, or mailbox IDs;
- data mappings and configured systems of record;
- webhook subscriptions, pull cursors, and reconciliation checkpoints;
- rate-limit state and concurrency limits;
- current state, last success, freshness, backlog, and error summary;
- credential expiry, rotation, revocation, and reauthorization status.

### 2.3 Connector lifecycle

```text
Unconfigured
  -> Awaiting authorization
  -> Validating
      -> Active
      -> Failed validation

Active
  -> Degraded
  -> Reauthorization required
  -> Suspended
  -> Revoked

Degraded or suspended
  -> Reconciled and active
  -> Revoked
```

Disabling a connector stops new outbound work, preserves inbound evidence and queued
items according to policy, and does not delete domain history.

### 2.4 Synchronization patterns

| Pattern | Use |
|---|---|
| Signed webhook | Low-latency provider changes; persist before acknowledging |
| Incremental pull | Recover missed changes using provider cursor, token, or timestamp |
| Scheduled reconciliation | Compare provider and platform state and identify drift |
| Durable outbound command | Send, publish, invite, reserve, commit, or create remotely |
| Internal event subscription | Trusted SETU/BHIV services with versioned event contracts |
| Managed file exchange | Legacy, sovereign, on-premises, or air-gapped batch transfer |

Webhooks are an acceleration mechanism, not the sole source of truth. Critical
integrations also use incremental pull or scheduled reconciliation.

### 2.5 Approval classes

| Approval class | Examples |
|---|---|
| Connection approval | Install connector, grant tenant access, approve scopes, select external account |
| Mapping approval | Change system of record, field mapping, deletion behavior, or conflict policy |
| Content approval | Publish social content, send governed campaigns, release external documents |
| Commercial approval | Price, credit, budget, reservation, order, invoice, or fulfillment commitment |
| Privacy and consent approval | Outreach purpose, recording, transcription, export, personal-data synchronization |
| Administrative approval | Domain-wide delegation, organization installation, service account, bulk backfill |
| Recovery approval | Replay an uncertain external effect, override quarantine, or force reconciliation |

## 3. Integration catalog

| ID | Integration | Primary role | Direction |
|---|---|---|---|
| INT-01 | SETU | ERP and platform host integration | Bidirectional |
| INT-02 | Artha | Finance, pricing, credit, and commercial authority | Bidirectional |
| INT-03 | Sampada | Catalog, asset, inventory, and resource availability | Bidirectional |
| INT-04 | Niyantran | Governed tasks, assignments, approvals, and control | Bidirectional |
| INT-05 | Logistics | Fulfillment feasibility and delivery state | Bidirectional |
| INT-06 | Email | Commercial email delivery and engagement capture | Bidirectional |
| INT-07 | Calendar | Availability, meetings, invitations, and updates | Bidirectional |
| INT-08 | WhatsApp | Approved conversational and template messaging | Bidirectional |
| INT-09 | LinkedIn | Approved organization publishing and supported lead/ad exchange | Bidirectional within granted products |
| INT-10 | Instagram | Business publishing and supported engagement capture | Bidirectional within granted products |
| INT-11 | YouTube | Video publishing, processing state, and analytics | Bidirectional |
| INT-12 | GitHub | Repository artifacts, issues, projects, and evidence | Bidirectional within selected repositories |
| INT-13 | Notion | Approved knowledge, briefs, playbooks, and linked records | Bidirectional within shared pages/databases |
| INT-14 | Google Workspace | Gmail, Calendar, Drive, Docs, and directory services | Bidirectional by enabled service |
| INT-15 | Microsoft 365 | Outlook, Calendar, OneDrive, SharePoint, Teams, and directory | Bidirectional by enabled service |
| INT-16 | Voice Platform | Calls, recordings, transcripts, and dispositions | Bidirectional |
| INT-17 | Knowledge Platform | Governed retrieval and publication of commercial knowledge | Bidirectional |

## 4. Detailed integration definitions

## 4.1 SETU

**Purpose:** Integrate CIOP with the SETU enterprise platform or ERP so commercial
operations can use shared organization, customer, product, order, finance, identity, and
administrative context without duplicating SETU authority. CIOP capabilities may also
be exposed inside SETU as an embedded or linked module.

**Direction of data flow:**

- SETU to CIOP: tenant and organization context, approved customer/master references,
  product or service references, order and invoice status, enterprise user context, and
  relevant lifecycle events.
- CIOP to SETU: qualified commercial outcomes, approved customer updates, accepted
  proposals, order or fulfillment requests, commercial activity summaries, and
  capability links.
- Bidirectional rule: each entity and field has one declared system of record. Cross-
  platform updates use commands and events, never shared-table writes.

**Authentication:** OIDC/OAuth token exchange for user journeys; workload identity and
mTLS for service calls; signed event envelopes for asynchronous traffic. Tokens carry
tenant, actor, purpose, audience, contract version, and permitted scopes.

**Approval requirements:** Tenant administrator approval to connect SETU and enable CIOP
capabilities; architecture/data-owner approval for system-of-record or mapping changes;
normal domain approval for customer, order, financial, export, or other consequential
commands.

**Failure handling:** Persist inbound events before processing; deduplicate by event ID;
retry transient failures with backoff; quarantine incompatible schemas or invalid
mappings; route ownership conflicts for review; maintain reconciliation checkpoints;
show SETU freshness in dependent workspaces. Unknown outcomes are resolved using SETU
operation IDs before retry.

## 4.2 Artha

**Purpose:** Connect pricing, finance, budget, tax, credit, invoice, payment, and
commercial approval authority to sales, proposal, campaign, and executive workflows.
The assumed boundary must be confirmed against the final Artha contract.

**Direction of data flow:**

- Artha to CIOP: price books, currencies, tax rules, budget availability, credit posture,
  invoice and payment status, and finance approval decisions.
- CIOP to Artha: pricing requests, discount requests, approved quote or proposal
  commitments, budget reservations, order/billing triggers, and supporting evidence.
- Artha remains authoritative for financial postings, credit, invoice, and payment
  state; CIOP owns commercial workflow context and references Artha outcomes.

**Authentication:** Workload identity with mTLS and short-lived service tokens; signed
requests and events; actor delegation metadata for user-originated financial requests.

**Approval requirements:** Finance approval for non-standard price, discount, credit,
budget, tax exception, invoice-impacting change, write-off, or commitment above delegated
authority. Connection and mapping changes require finance-system administration.

**Failure handling:** Fail closed when current price, tax, budget, or credit validation is
mandatory. Cache only explicitly cacheable reference data with expiry. Retry safe reads;
use idempotent financial request IDs; compensate uncommitted reservations; never retry an
uncertain posting until Artha reconciliation confirms whether it succeeded.

## 4.3 Sampada

**Purpose:** Provide product, service, asset, inventory, entitlement, capacity, or
resource catalog information and support governed reservation or allocation.
The exact asset boundary is an explicit contract assumption pending final Sampada APIs.

**Direction of data flow:**

- Sampada to CIOP: catalog items, versions, availability, capacity, eligibility,
  lifecycle status, allocation status, and resource constraints.
- CIOP to Sampada: availability checks, reservation requests, approved commitments,
  release requests, and commercial demand signals.
- Sampada owns catalog and availability truth; CIOP owns opportunity, proposal, campaign,
  and customer context.

**Authentication:** Workload identity over mTLS or scoped OAuth; signed availability and
reservation events; tenant and resource scopes on every request.

**Approval requirements:** Catalog connection and mapping approval by platform and
product owners; commercial or operations approval for constrained, scarce, high-value,
or policy-controlled reservations; override approval for catalog exceptions.

**Failure handling:** Use version or ETag checks; expire unconfirmed reservations;
release reservations through compensation when downstream work fails; reject stale
availability for binding commitments; reconcile allocation state; quarantine unmapped
catalog versions instead of silently substituting products.

## 4.4 Niyantran

**Purpose:** Exchange governed tasks, assignments, controls, approvals, and operational
decisions with Niyantran while preserving its authority over the workflows assigned to
it. The final responsibility split must be confirmed through its contract.

**Direction of data flow:**

- CIOP to Niyantran: approval requests, governed task requests, assignment context,
  deadlines, supporting evidence references, escalation requests, and cancellation
  commands.
- Niyantran to CIOP: accepted assignments, task state, approval decisions, policy
  receipts, escalations, completion evidence, and rejection reasons.
- CIOP does not infer approval from task completion. Only a signed, valid decision
  contract changes a governed commercial workflow.

**Authentication:** Service identity, mTLS, signed governance envelope, audience-bound
tokens, and actor/authority delegation metadata.

**Approval requirements:** Niyantran policy determines required approvers, separation of
duty, delegation, timeout, and escalation. Connector installation, workflow mapping, and
authority mapping require governance administrator approval.

**Failure handling:** Keep the commercial workflow pending when a decision is unknown;
deduplicate tasks by correlation and request ID; reconcile overdue or missing state;
reject unsigned or expired decisions; route authority mismatch to manual review; never
autonomously release a high-impact action because Niyantran is unavailable.

## 4.5 Logistics

**Purpose:** Check delivery or service feasibility, create governed fulfillment
requests, and track shipment, appointment, proof-of-delivery, return, or service status.

**Direction of data flow:**

- CIOP to Logistics: feasibility request, approved fulfillment order, destination,
  service level, scheduling constraints, cancellation, and return request.
- Logistics to CIOP: feasibility response, carrier/reference IDs, milestone events,
  estimated arrival, exception, proof of delivery, completion, and return status.
- The logistics provider owns physical fulfillment state; CIOP owns the customer and
  commercial context.

**Authentication:** OAuth or workload credentials stored through the secrets manager;
mTLS where supported; signed webhooks with replay protection and provider account scope.

**Approval requirements:** Binding fulfillment, expedited service, address change after
commitment, cancellation, return exception, or cost above threshold requires the
configured commercial or operations approval.

**Failure handling:** Persist and deduplicate webhooks; circuit-break unavailable
providers; retry idempotent requests; poll for missing milestones; expose stale status;
reconcile unknown fulfillment outcomes before recreating an order; escalate failed or
late delivery according to SLA.

## 4.6 Email

**Purpose:** Send and receive commercial email, capture replies and delivery outcomes,
and attach permitted correspondence to customer, campaign, opportunity, or case
timelines.

**Direction of data flow:**

- CIOP to provider: approved individual or campaign messages, attachments or secure
  links, reply routing, scheduling, and cancellation where supported.
- Provider to CIOP: message ID, delivery, bounce, complaint, reply, thread metadata,
  opt-out, and mailbox synchronization events.
- CIOP stores provider-neutral communication history and evidence; mailbox content is
  minimized according to tenant policy.

**Authentication:** Delegated OAuth for user mailboxes or approved service identity for
shared/transactional sending; least-privilege scopes; DKIM, SPF, and DMARC configuration
for sending domains. The Google Workspace or Microsoft 365 connector may implement this
logical Email port.

**Approval requirements:** User or tenant administrator connection grant; verified
sending domain; consent, purpose, quiet-hour, suppression, and frequency checks;
campaign or content approval for bulk or regulated communication; attachment/export
approval where required.

**Failure handling:** Use stable idempotency/message keys; retry transient provider
errors; suppress hard bounces and complaints; stop after opt-out; quarantine malware or
policy-failing attachments; reconcile unknown send outcomes before retry; preserve
drafts and show delayed delivery when the provider is unavailable.

## 4.7 Calendar

**Purpose:** Read permitted availability, schedule and update meetings, synchronize
invitations and responses, and connect meeting outcomes to commercial workflows.

**Direction of data flow:**

- Calendar to CIOP: free/busy data, permitted event details, attendee response,
  cancellation, reschedule, and provider event version.
- CIOP to Calendar: meeting create/update/cancel requests, invitations, reminders,
  conferencing requests, and approved agenda or document links.
- The calendar provider owns the external event; CIOP owns commercial meeting purpose,
  preparation, tasks, and outcome records.

**Authentication:** Delegated OAuth with the smallest calendar scopes; service account or
application permission only for approved shared-resource scenarios. Google Workspace or
Microsoft 365 may implement the logical Calendar port.

**Approval requirements:** User consent or administrator grant; organizer authority;
policy approval for external attendees, recording, transcription, sensitive attachments,
or broad calendar access.

**Failure handling:** Use provider event IDs, versions, and ETags; apply optimistic
concurrency; preserve both sides of conflicting edits for review; renew subscriptions;
perform incremental resynchronization after cursor expiry; do not create a duplicate
meeting after an uncertain timeout without provider lookup.

## 4.8 WhatsApp

**Purpose:** Support approved business-initiated templates and user-initiated
conversations while maintaining consent, opt-out, delivery, and conversation evidence.

**Direction of data flow:**

- CIOP to WhatsApp provider: approved template messages, session replies, permitted
  media, and message status queries.
- Provider to CIOP: inbound messages, delivery/read/failure receipts, template status,
  account quality signals, and opt-out indications.
- Contact eligibility and commercial context remain in CIOP; the provider owns channel
  delivery state.

**Authentication:** Approved business account and sender identity using provider OAuth
or access tokens held in the secrets manager; signed webhook validation; account,
tenant, and sender scopes.

**Approval requirements:** Explicit channel consent and purpose; approved templates for
business-initiated messaging; campaign/content approval; jurisdiction, frequency,
session-window, and quiet-hour checks; administrator approval for sender onboarding.

**Failure handling:** Reject unapproved templates; honor opt-out immediately; persist
delivery receipts; retry only retryable provider errors; validate media before send;
quarantine malformed inbound content; pause sending on quality or authorization
degradation; reconcile uncertain outcomes using provider message ID.

## 4.9 LinkedIn

**Purpose:** Publish approved organization content and exchange lead, campaign, page, or
engagement data only through LinkedIn products and permissions explicitly granted to
the tenant.

**Direction of data flow:**

- CIOP to LinkedIn: approved organization posts, media, campaign requests, or lead-form
  configuration where the tenant has the corresponding product access.
- LinkedIn to CIOP: post status, supported engagement analytics, approved lead-form or
  advertising data, and webhook/provider status where available.
- No scraping, personal-profile automation, or unsupported inbox automation is part of
  the architecture.

**Authentication:** LinkedIn OAuth application authorization with approved products,
organization/page role checks, short-lived access where applicable, and encrypted token
storage.

**Approval requirements:** Tenant administrator authorization; LinkedIn application and
product approval; organization-page administrator grant; content, campaign, budget,
privacy, and lead-use approval as applicable.

**Failure handling:** Detect missing product permission separately from outages; respect
quotas and retry instructions; schedule rather than burst; preserve failed publications
for manual review; poll or reconcile uncertain publication state; alert on role or scope
drift; disable unsupported features without degrading unrelated social connectors.

## 4.10 Instagram

**Purpose:** Publish approved content to eligible business accounts and capture supported
media, comment, mention, and performance events for marketing operations.

**Direction of data flow:**

- CIOP to Instagram provider: approved media containers, captions, publication
  commands, replies or moderation actions where supported and permitted.
- Provider to CIOP: publication state, media IDs, supported comments/mentions,
  engagement metrics, account status, and webhook events.
- The design targets supported professional/business account interfaces and does not use
  credential sharing or scraping.

**Authentication:** Meta OAuth with the required business, page, and Instagram account
grants; tenant-scoped token storage; signed webhook verification.

**Approval requirements:** Business account administrator grant; content and brand
approval; rights approval for media; campaign approval where applicable; consent and
policy approval before using engagement data for direct outreach.

**Failure handling:** Validate media type, size, duration, and processing state before
publication; use quota-aware retry; recreate expired upload containers safely; persist
and replay webhooks; reconcile uncertain posts using provider media/container ID;
quarantine policy-rejected content for review.

## 4.11 YouTube

**Purpose:** Upload and manage approved videos and metadata, monitor processing and
publication state, and collect permitted channel and video analytics.

**Direction of data flow:**

- CIOP to YouTube: approved video upload, title, description, tags, thumbnail, playlist,
  visibility, scheduling, captions, and metadata updates.
- YouTube to CIOP: upload and processing state, publication ID, policy or copyright
  status, comments where enabled, and analytics.
- Source media remains in Document Management; YouTube owns channel publication and
  processing state.

**Authentication:** Google OAuth delegated by the channel owner; service identity only
where the API and tenant policy support it; channel-scoped grants and encrypted refresh
tokens.

**Approval requirements:** Channel-owner authorization; content, brand, legal, rights,
and publication approval; explicit authority for visibility or deletion changes.

**Failure handling:** Use resumable upload and checksums; persist upload session state;
poll asynchronous processing; honor quota limits; quarantine copyright or policy
failures; reconcile by video ID before re-upload; avoid duplicate publication after
network timeout.

## 4.12 GitHub

**Purpose:** Connect selected repositories, issues, projects, releases, and evidence to
commercial solution delivery, partner collaboration, product feedback, and governed
technical artifacts.

**Direction of data flow:**

- GitHub to CIOP: permitted repository metadata, issue/project state, pull-request or
  release references, deployment/evidence events, and signed webhook deliveries.
- CIOP to GitHub: create or update approved issues, comments, project references, status
  links, or evidence references within granted repositories.
- Source code is not copied into CIOP by default. Repository content ingestion requires
  an explicit knowledge or document policy.

**Authentication:** GitHub App installation is preferred for organization/repository
scoping and short-lived tokens; delegated OAuth is used only for user actions that
require it; webhook signatures are mandatory.

**Approval requirements:** Organization or repository owner installation approval;
repository selection; permission review; approval for creating issues/comments or
ingesting private content; security approval for code or secret-sensitive data.

**Failure handling:** Verify and deduplicate webhook deliveries; backfill missed events;
honor primary and secondary rate limits; alert on installation or permission drift;
quarantine payloads from deleted or unauthorized repositories; retry idempotent actions
and reconcile uncertain issue/comment creation before replay.

## 4.13 Notion

**Purpose:** Synchronize approved pages and databases containing briefs, playbooks,
research, account plans, and knowledge while preserving Notion sharing boundaries.

**Direction of data flow:**

- Notion to CIOP: shared page/database content, properties, versions, references, and
  configured change metadata.
- CIOP to Notion: approved pages, database records, status updates, and links generated
  by commercial workflows.
- Only explicitly shared pages or databases participate. Knowledge authority and
  publication state are declared per collection.

**Authentication:** Notion OAuth or tenant-managed integration token with explicit page
and database grants; token stored by secret reference and scoped to one tenant
connection.

**Approval requirements:** Workspace owner installation; page/database owner sharing;
mapping approval; publication/import approval for governed knowledge; classification
review before synchronizing sensitive content.

**Failure handling:** Use page versions and edit timestamps; retry rate-limited requests;
produce partial synchronization reports; quarantine unsupported blocks or invalid
property mappings; retain source links when conversion is incomplete; route concurrent
edit conflicts to review.

## 4.14 Google Workspace

**Purpose:** Provide a governed suite connector for Gmail, Calendar, Drive, Docs,
directory, and related services used by commercial operators.

**Direction of data flow:**

- Google Workspace to CIOP: permitted messages, events, files, document metadata,
  directory references, change notifications, and incremental synchronization results.
- CIOP to Google Workspace: approved emails, calendar events, files, document updates,
  comments, or shared links through the relevant logical capability.
- Each enabled service has separate scopes, mappings, checkpoints, retention, and
  system-of-record rules. Gmail and Calendar may implement the logical Email and
  Calendar integrations rather than duplicating them.

**Authentication:** Google OAuth for delegated users; service accounts and domain-wide
delegation only after explicit domain administrator and security approval; least-
privilege scopes and encrypted refresh tokens.

**Approval requirements:** User consent or domain administrator grant; service-by-
service scope approval; shared-drive or directory approval; separate approval for
domain-wide delegation, bulk backfill, sensitive scopes, export, or external sharing.

**Failure handling:** Maintain per-service sync tokens and checkpoints; renew watch
channels; recover expired tokens through bounded backfill; honor quota and retry
headers; suspend on revocation; isolate failure to one Google service; reconcile file,
mail, or calendar operations using provider IDs before retry.

## 4.15 Microsoft 365

**Purpose:** Provide a governed suite connector for Outlook, Calendar, OneDrive,
SharePoint, Teams, and Microsoft Entra directory services.

**Direction of data flow:**

- Microsoft 365 to CIOP: permitted messages, events, files, sites, Teams references,
  directory objects, change notifications, and delta-query results.
- CIOP to Microsoft 365: approved mail, meetings, files, list/site updates, Teams
  notifications, and shared links through the relevant logical capability.
- Service-level boundaries prevent a mail failure from affecting SharePoint or Teams.
  Outlook and Calendar may implement the logical Email and Calendar ports.

**Authentication:** Microsoft Entra OAuth using delegated permission for user actions or
application permission for explicitly approved service scenarios; tenant admin consent
for privileged scopes; certificate or managed identity preferred for workloads.

**Approval requirements:** User or tenant administrator consent; site/team owner
approval; application-permission and directory-scope security review; document sharing,
export, recording, or Teams publication approval where applicable.

**Failure handling:** Use delta queries and subscription renewal; handle throttling and
retry guidance; resume per-service checkpoints; suspend revoked grants; reconcile
unknown remote creates by provider ID or immutable identifier; expose partial service
degradation instead of declaring the whole suite unavailable.

## 4.16 Voice Platform

**Purpose:** Initiate or receive approved calls, capture call state and disposition, and
process recordings or transcripts where lawful and authorized.

**Direction of data flow:**

- CIOP to Voice Platform: approved call request, destination, caller identity, campaign
  or case context, permitted script or prompt, recording/transcription settings, and
  callback instructions.
- Voice Platform to CIOP: call state, duration, disposition, recording reference,
  transcript, delivery failure, consent marker, and provider receipt.
- CIOP owns commercial context and approved outcome; the provider owns telephony
  execution and media-processing state.

**Authentication:** Workload identity plus provider account credentials held in the
secrets manager; signed callbacks; tenant, number, campaign, and purpose scopes.

**Approval requirements:** Outbound-call consent and purpose; jurisdiction and quiet-hour
checks; approved caller identity; recording and transcription consent; campaign or
supervisor approval; elevated approval for automated or high-volume calling.

**Failure handling:** Reconcile asynchronous call states; never redial an uncertain call
without provider lookup; quarantine recordings with missing consent or classification;
retry transcript processing independently from the call; route unknown disposition to
manual review; suspend campaigns on quality, complaint, or authorization thresholds.

## 4.17 Knowledge Platform

**Purpose:** Retrieve trusted commercial, product, policy, partner, operational, and
institutional knowledge and publish approved knowledge artifacts while preserving source
ownership, access policy, citations, and version history.

**Direction of data flow:**

- Knowledge Platform to CIOP: permission-filtered search results, content, citations,
  source versions, classification, validity dates, and retrieval evidence.
- CIOP to Knowledge Platform: approved articles, playbooks, summaries, metadata,
  taxonomy, supersession, retirement, and index-inclusion commands.
- Source repositories remain authoritative unless a collection explicitly assigns
  publication ownership to CIOP.

**Authentication:** Workload identity with tenant, collection, classification, purpose,
  and retrieval scopes; delegated actor context for user queries; signed publication and
  indexing events.

**Approval requirements:** Collection connection and access approval; knowledge-owner
approval for publication, supersession, or retirement; classification and legal review
for restricted content; explicit approval for inclusion in AI retrieval.

**Failure handling:** Require citations and source versions for governed answers; mark
stale indexes and fall back to approved source links; reject results outside actor
permission; quarantine parsing or classification failures; route conflicting authority
to review; disable AI retrieval when permission filtering or citation integrity cannot
be proven.

## 5. Conflict and ownership policy

Every synchronized object or field declares:

- canonical object and provider object;
- system of record and allowed writers;
- provider ID, platform ID, version, and correlation ID;
- merge rule and null/empty semantics;
- deletion, archive, and tombstone behavior;
- last provider change and last verified timestamp;
- conflict severity and responsible owner.

Allowed outcomes are:

```text
REMOTE_WINS
CIOP_WINS
MERGED_BY_RULE
PENDING_REVIEW
BLOCKED
```

Last-write-wins is prohibited for pricing, credit, consent, identity, publication,
approval, fulfillment, classification, financial state, and government records.

## 6. Outbound action safety

Before email, social publishing, WhatsApp, voice, calendar invitation, document export,
ERP commitment, resource reservation, or fulfillment:

1. authenticate actor or workload;
2. bind tenant and connector account;
3. authorize purpose, record, and provider scopes;
4. verify system-of-record and current version;
5. evaluate consent, preference, jurisdiction, and channel policy;
6. validate content, file, audience, and destination;
7. obtain mandatory approvals;
8. reserve an idempotency key and persist the requested effect;
9. execute through the connector worker and provider rate limiter;
10. persist provider receipt and emit audit/evidence;
11. reconcile unknown outcomes before any retry.

## 7. Failure taxonomy and response

| Failure | Required response |
|---|---|
| Authentication expired or revoked | Suspend new work, notify owner, preserve backlog, require reauthorization |
| Missing provider scope | Fail closed, identify missing scope, do not request broader scope automatically |
| Rate limited | Honor retry guidance, reduce concurrency, preserve ordering where required |
| Provider unavailable | Open circuit, retain durable work, expose degraded freshness, retry with backoff |
| Invalid payload or mapping | Do not retry unchanged; quarantine and route to mapping review |
| Duplicate webhook | Acknowledge and ignore using delivery ID, event ID, or payload hash |
| Out-of-order event | Compare version and time, hold if necessary, then reconcile |
| Cursor or subscription expired | Perform bounded backfill and establish a new checkpoint |
| Partial batch | Commit successful item checkpoints and retry only failed items |
| Contract/schema change | Quarantine incompatible payload, alert contract owner, use version adapter |
| Remote success with local timeout | Query provider using idempotency or remote reference before retry |
| Local success with remote rejection | Mark external effect failed and run compensation or operator workflow |
| Consent or approval changed while queued | Re-evaluate immediately before execution and cancel if no longer valid |
| Data residency violation | Block transfer, preserve evidence, notify security/privacy owner |

## 8. Observability and operator controls

Every connector publishes:

- configuration and authorization state;
- health and readiness;
- request count, success rate, latency, and provider error categories;
- rate-limit capacity and throttled work;
- webhook age, pull cursor age, and last reconciliation;
- queue depth, oldest item age, retry count, quarantine count, and dead letters;
- inbound and outbound freshness by object type;
- provider versus platform drift;
- credential and subscription expiry;
- tenant and business impact without leaking payload content.

Operations may acknowledge, pause, resume, drain, reauthorize, replay safe work,
quarantine, reconcile, or disable a connector according to role. Replay of an uncertain
external effect requires provider lookup and may require recovery approval.

## 9. BHIV platform dependency integration

| Service | Contract role |
|---|---|
| Agentic Fabric | Tool invocation and agent execution behind AI Gateway; no direct domain authority |
| Capability Fabric | Connector/capability manifest discovery, compatibility, lifecycle, and tenant enablement |
| Identity Service | OIDC identity, organizations, roles, service identities, and token exchange |
| Governance Service | Policy posture, authority validation, approval requirements, and decision receipts |
| Observability Platform | OpenTelemetry ingestion, SLOs, alert routing, and operational views |
| Replay Framework | Workflow/event reconstruction, safe replay planning, and divergence reporting |
| Evidence Service | Evidence bundles, lineage, payload hashes, provider receipts, and approval references |

## 10. Architecture assumptions requiring contract confirmation

The architecture treats Artha as finance/commercial authority, Sampada as catalog and
resource authority, and Niyantran as governed work/control authority because final
service contracts were not supplied. Before implementation, owners must confirm:

- canonical entities and system-of-record boundaries;
- API and event schemas, versions, and compatibility policy;
- identity, tenant, delegation, and authority claims;
- synchronous versus asynchronous operations;
- idempotency and provider-operation lookup;
- approval and evidence receipts;
- retention, residency, and deletion responsibilities;
- service levels, rate limits, backfill, and reconciliation endpoints.

## 11. Phase 5 acceptance criteria

1. All 17 named integrations implement the five required definitions: purpose, direction
   of data flow, authentication, approval requirements, and failure handling.
2. No connector reads or writes a domain database directly.
3. Every outbound external effect is durable, idempotent, authorized, and auditable.
4. Every critical inbound path supports duplicate detection and missed-event recovery.
5. Every synchronized field has a declared system of record and conflict policy.
6. Revoked authorization stops new work without deleting queued or historical evidence.
7. Unknown remote outcomes are reconciled before retry.
8. Consent and approval are re-evaluated immediately before execution.
9. Connector failure is isolated and visible as freshness, backlog, and business impact.
10. Social integrations use only supported, granted APIs and never depend on scraping.
11. Suite connectors isolate service scopes and failures.
12. Restricted knowledge or government data fails closed when permission filtering,
    residency, classification, or citation integrity is uncertain.
