# 3. Modular Capability Architecture

## 3.1 Meaning of independently attachable

Every required capability is a logical product module with its own:

- identity and semantic version;
- accountable owner;
- owned data and invariants;
- commands, queries, and events;
- declared dependencies and compatibility ranges;
- permissions and approval actions;
- UI routes, panels, widgets, and actions;
- configuration and secret references;
- database migrations and data-retention policy;
- health, metrics, logs, traces, and evidence obligations;
- installation, enablement, upgrade, draining, disablement, and removal behavior.

Capabilities may initially run inside the Commercial Core modular monolith. Attachability
is preserved by contract and ownership, not by forcing premature microservices.

## 3.2 Standard capability package

```text
capability/
  domain/          entities, value objects, invariants, domain events
  application/     commands, queries, handlers, workflows, ports
  api/             REST schemas, handlers, error contracts
  events/          published and consumed message contracts
  infrastructure/  repositories and adapter implementations
  ui/              routes, panels, widgets, commands
  manifest/        version, scopes, dependencies, health, lifecycle
  migrations/      owned schema changes and compatibility notes
  tests/           domain, contract, integration, tenancy, failure tests
```

## 3.3 Common attachment contract

| Contract area | Requirement |
|---|---|
| Capability identity | stable ID, publisher, semantic version, platform compatibility |
| Data ownership | named aggregates; private schema/repository; no shared table writes |
| APIs | versioned commands and queries; stable errors; idempotency for mutations |
| Events | declared produced/consumed events; schema version; partition/order rule |
| Dependencies | required versus optional; version range; failure/degraded behavior |
| Permissions | read/write/admin scopes plus high-impact approval actions |
| UI | routes and workspace slots; no unrestricted script or storage access |
| Configuration | typed schema, defaults, tenant overrides, secret references |
| Migrations | forward compatibility, rollback/forward-fix plan, tenant impact |
| Health | liveness, readiness, behavioral dependency checks, compatibility |
| Observability | module/capability ID in traces, metrics, logs, SLOs |
| Evidence | governed actions and artifacts that require audit, lineage, or replay |
| Lifecycle | discover, validate, approve, enable, degrade, drain, disable, remove |

## 3.4 Capability lifecycle

```text
Discovered
   -> Validated
      -> Rejected
      -> Awaiting approval
         -> Enabled
            -> Degraded -> Enabled
            -> Draining -> Disabled
                              -> Enabled
                              -> Removed
```

Lifecycle rules:

1. Discovery reads metadata only; it does not execute capability code.
2. Validation checks signature, checksum, compatibility, dependencies, permissions,
   migrations, health, security, and evidence obligations.
3. Enablement is tenant-scoped.
4. Disablement blocks new commands before draining workflows.
5. Removal never deletes historical business or audit records automatically.
6. A capability may expose historical data read-only after disablement.

## 3.5 Communication rules

```text
Capability command
   -> owning API/handler
   -> authorization and domain validation
   -> owned storage + outbox commit
   -> published event

Another capability
   -> consumes event or calls documented API
   -> never writes the producer's storage

Multi-capability process
   -> durable workflow
   -> commands each owning capability
   -> compensates completed steps when required
```

---

# 4. Required Capability Boundaries

## 4.1 CRM

### Boundary

| Field | Definition |
|---|---|
| Capability ID | `crm` |
| Purpose | provide the customer/account operating context: accounts, hierarchy, ownership, lifecycle, relationships, interaction timeline, and Customer 360 projections |
| Owner | Customer Platform |
| Owns | Account, AccountHierarchy, AccountOwnership, CustomerLifecycle, RelationshipGraph, InteractionReference, Customer360Projection |
| Does not own | Contact master data, consent, leads, opportunities, support cases, campaign state, external provider credentials |

CRM composes customer context from other capabilities but does not absorb their source of
truth. Contact records remain owned by Contact Management; consent remains a separate
privacy authority.

### Inputs

| Input | Source | Required | Handling |
|---|---|---:|---|
| account create/update command | workspace, import, SETU | yes | validate tenant, ownership, hierarchy and version |
| contact and affiliation events | Contact Management | optional | update Customer 360 projection |
| lead conversion event | Lead Management | optional | link demand history to account |
| opportunity/campaign/support/success events | owning capabilities | optional | append timeline references and summary projections |
| account master-data changes | SETU/ERP adapter | optional | apply system-of-record and conflict policy |
| tenant, actor and policy context | platform | yes | enforce isolation and action authority |

### Outputs

| Output | Consumer |
|---|---|
| canonical account/account hierarchy | Sales, Campaigns, Success, Support, Partners |
| Customer 360 read model | workspaces and AI Gateway |
| ownership and lifecycle state | Lead routing, Opportunity, Analytics |
| duplicate/merge review request | data steward task queue |
| account lifecycle events | Event Bus, Analytics, Audit |

Published events:

- `com.ciop.account.created.v1`
- `com.ciop.account.changed.v1`
- `com.ciop.account.owner_changed.v1`
- `com.ciop.account.lifecycle_changed.v1`
- `com.ciop.account.merge_requested.v1`
- `com.ciop.account.merged.v1`

### APIs

| Method and path | Purpose |
|---|---|
| `POST /api/v1/accounts` | create account |
| `GET /api/v1/accounts/{id}` | retrieve authorized account |
| `PATCH /api/v1/accounts/{id}` | version-controlled update |
| `GET /api/v1/accounts/{id}/customer-360` | composed customer projection |
| `GET /api/v1/accounts/{id}/timeline` | paginated interaction timeline |
| `POST /api/v1/accounts/{id}/relationships` | add account relationship |
| `POST /api/v1/accounts/{id}:request-merge` | create governed merge review |
| `POST /api/v1/accounts/{id}:assign-owner` | assign accountable owner |

### Dependencies

| Dependency | Type | Behavior if unavailable |
|---|---|---|
| Tenant and Identity | required | block tenant-scoped commands |
| Authorization/Policy | required | fail closed for protected actions |
| Contact Management | optional for base CRM | account operations continue; contact panels show stale/unavailable |
| Integration Hub | optional | local operation continues; external freshness degrades |
| Event Bus/Outbox | required for propagation | commit retains outbox until broker recovers |
| Audit/Evidence | required for merge/ownership actions | block governed mutation if durable audit intent fails |
| Analytics/Search | optional | commands continue; projections/search may be stale |

### Extension points

- account field packs and industry schemas;
- account lifecycle models;
- hierarchy and relationship types;
- merge/deduplication providers;
- ownership and routing policies;
- Customer 360 timeline cards;
- account scoring/risk providers;
- import/export mappings;
- workspace widgets and commands.

### Attachment behavior

- **Enable:** create owned schema, register APIs/events, build account projections.
- **Degraded:** account CRUD remains available if optional projections/connectors fail.
- **Disable:** stop new mutations, drain merge/assignment workflows, preserve read-only
  account history.
- **Replacement:** export versioned accounts and relationships through public contracts;
  consumers continue through compatibility adapter.

---

## 4.2 Campaign Management

### Boundary

| Field | Definition |
|---|---|
| Capability ID | `campaign-management` |
| Purpose | plan, approve, schedule, activate, pause, complete, and measure multi-channel campaigns and customer journeys |
| Owner | Campaign Platform |
| Owns | Campaign, CampaignVersion, CampaignObjective, AudienceReference, ChannelPlan, JourneyDefinition, Schedule, CampaignBudgetReference, CampaignState |
| Does not own | contact consent, audience member truth, content asset bytes, provider publication state, attribution metric definitions |

### Inputs

| Input | Source | Required | Handling |
|---|---|---:|---|
| campaign brief/objective | marketer/workspace | yes | validate required objectives and owner |
| audience definition or immutable snapshot reference | Audience/CRM | yes before activation | validate freshness and eligibility |
| content asset/version references | Content/Document Management | yes by channel | require approved publishable version |
| channel availability | Integration Layer | yes by selected channel | capability check before approval |
| consent and policy posture | Consent/Authorization | yes before activation | fail closed |
| budget allocation/reference | Marketing Planning/Artha | optional by tenant | enforce threshold/approval |
| performance/engagement events | connectors/analytics | optional | update operational projection |

### Outputs

- approved, scheduled, active, paused, completed, or cancelled campaign state;
- immutable activation plan;
- channel execution jobs for Outreach and Social Publishing;
- campaign readiness findings;
- performance and attribution input events;
- approval and activation evidence.

Published events:

- `com.ciop.campaign.created.v1`
- `com.ciop.campaign.submitted_for_approval.v1`
- `com.ciop.campaign.approved.v1`
- `com.ciop.campaign.activated.v1`
- `com.ciop.campaign.paused.v1`
- `com.ciop.campaign.completed.v1`
- `com.ciop.campaign.failed.v1`

### APIs

| Method and path | Purpose |
|---|---|
| `POST /api/v1/campaigns` | create campaign draft |
| `GET /api/v1/campaigns/{id}` | retrieve campaign and current version |
| `PATCH /api/v1/campaigns/{id}` | update draft using entity version |
| `POST /api/v1/campaigns/{id}/versions` | create immutable plan version |
| `POST /api/v1/campaigns/{id}:validate` | run readiness checks |
| `POST /api/v1/campaigns/{id}:submit-for-approval` | start approval workflow |
| `POST /api/v1/campaigns/{id}:schedule` | set approved schedule |
| `POST /api/v1/campaigns/{id}:activate` | start channel workflows |
| `POST /api/v1/campaigns/{id}:pause` | pause future channel work |
| `GET /api/v1/campaigns/{id}/performance` | read operational performance projection |

### Dependencies

| Dependency | Type | Behavior if unavailable |
|---|---|---|
| CRM/Audience reference | required for targeted campaign | draft allowed; activation blocked |
| Consent and Policy | required | activation blocked |
| Content/Document Management | required when content is used | activation blocked for missing approved asset |
| Workflow/Approval | required for governed activation | campaign remains draft/pending |
| Outreach/Social Publishing | optional by channel | affected channel unavailable; other channels may proceed if policy allows |
| Integration Hub | required for external channels | channel marked unavailable/degraded |
| Analytics | optional | execution proceeds; performance view is stale |

### Extension points

- campaign types and objective templates;
- journey step types;
- channel planners and eligibility rules;
- audience resolvers;
- budget policies;
- experiment/variant strategies;
- approval matrices;
- readiness validators;
- attribution providers;
- performance widgets.

### Attachment behavior

- Can run as planning-only without external channel capabilities.
- Adding Outreach or Social Publishing registers new channel types through manifest
  extension points.
- Disabling stops new activations, requests channel drain/pause, and preserves historical
  campaign versions and evidence.

---

## 4.3 Social Publishing

### Boundary

| Field | Definition |
|---|---|
| Capability ID | `social-publishing` |
| Purpose | prepare, approve, schedule, publish, monitor, and reconcile social-network content |
| Owner | Social and Community Platform |
| Owns | SocialPublication, PublicationVersion, ChannelAccountReference, PublicationSchedule, ProviderReceipt, ModerationDisposition, EngagementReference |
| Does not own | campaign plan, content master asset, consent, provider credentials, general customer/contact records |

### Inputs

| Input | Source | Required | Handling |
|---|---|---:|---|
| approved content/version reference | Content/Document Management | yes | verify hash, rights, classification and publication status |
| campaign reference | Campaign Management | optional | link performance and approval lineage |
| social account reference | Integration Hub | yes | resolve tenant-scoped connector account |
| channel/platform constraints | connector adapter | yes | validate media, text, scheduling and feature support |
| approval and brand posture | Workflow/Policy | required by tenant/action | fail closed when missing |
| locale, schedule and audience context | workspace/campaign | optional | apply timezone and regional policy |

### Outputs

- scheduled publication;
- provider submission and post ID;
- delivery/processing/failure receipt;
- exact published-content hash;
- engagement and moderation events;
- reconciliation findings and retry state.

Published events:

- `com.ciop.social.publication_scheduled.v1`
- `com.ciop.social.publication_sent.v1`
- `com.ciop.social.publication_failed.v1`
- `com.ciop.social.publication_cancelled.v1`
- `com.ciop.social.engagement_received.v1`
- `com.ciop.social.moderation_escalated.v1`

### APIs

| Method and path | Purpose |
|---|---|
| `POST /api/v1/social-publications` | create publication draft |
| `GET /api/v1/social-publications/{id}` | retrieve state and provider receipts |
| `POST /api/v1/social-publications/{id}:validate` | validate provider/media constraints |
| `POST /api/v1/social-publications/{id}:submit-for-approval` | request approval |
| `POST /api/v1/social-publications/{id}:schedule` | schedule approved version |
| `POST /api/v1/social-publications/{id}:publish-now` | start immediate publish workflow |
| `POST /api/v1/social-publications/{id}:cancel` | cancel when provider permits |
| `POST /api/v1/social-publications/{id}:reconcile` | verify unknown provider outcome |
| `GET /api/v1/social-publications/{id}/engagement` | read engagement projection |

### Dependencies

| Dependency | Type | Behavior if unavailable |
|---|---|---|
| Document/Content | required | cannot publish without immutable asset/version |
| Integration Hub/social connector | required | publication remains queued/degraded |
| Workflow | required | scheduled/retry process unavailable; preserve durable request |
| Policy/Approval/Evidence | required for governed publishing | block |
| Campaign | optional | standalone publication remains possible |
| Analytics | optional | publishing continues; engagement analytics stale |

### Extension points

- social-provider adapters;
- platform feature descriptors;
- media transforms and transcoding;
- hashtag/link processors;
- brand and moderation validators;
- scheduling strategies;
- engagement collectors;
- comment/reply workflows;
- archive and deletion adapters.

### Attachment behavior

- Provider adapters attach independently beneath this capability.
- Capability may be absent without breaking Campaign Management; social channels simply
  report unavailable.
- Disablement drains scheduled publications and preserves provider receipts.

---

## 4.4 Lead Management

### Boundary

| Field | Definition |
|---|---|
| Capability ID | `lead-management` |
| Purpose | capture, validate, deduplicate, enrich, qualify, route, nurture, reject, and convert commercial demand |
| Owner | Revenue Operations |
| Owns | Lead, LeadSource, Qualification, LeadScore, LeadAssignment, NurtureState, ConversionRecord |
| Does not own | durable contact/account master, opportunity after conversion, campaign, consent |

### Inputs

| Input | Source | Required | Handling |
|---|---|---:|---|
| form/import/referral/event/partner submission | Integration, Campaign, API | yes | normalize and validate source envelope |
| account/contact match candidates | CRM/Contact | optional | link or create review task |
| consent/channel eligibility | Consent | required for nurture/outreach | block ineligible action |
| enrichment result | extension provider | optional | record source, freshness and confidence |
| territory/assignment rules | Territory/Workflow | optional | queue until available or route fallback by policy |
| scoring signals | Analytics/AI extension | optional | preserve explanation and model/version |

### Outputs

- lead and timeline;
- validation, enrichment, score and qualification posture;
- owner assignment;
- nurture/engagement workflow request;
- duplicate/match review task;
- conversion references to Account, Contact, and Opportunity.

Published events:

- `com.ciop.lead.captured.v1`
- `com.ciop.lead.validated.v1`
- `com.ciop.lead.scored.v1`
- `com.ciop.lead.qualified.v1`
- `com.ciop.lead.assigned.v1`
- `com.ciop.lead.disqualified.v1`
- `com.ciop.lead.converted.v1`

### APIs

| Method and path | Purpose |
|---|---|
| `POST /api/v1/leads` | create/capture lead |
| `GET /api/v1/leads/{id}` | retrieve lead |
| `PATCH /api/v1/leads/{id}` | update allowed lead fields |
| `POST /api/v1/leads/{id}:validate` | run validation |
| `POST /api/v1/leads/{id}:enrich` | request enrichment |
| `POST /api/v1/leads/{id}:score` | compute score |
| `POST /api/v1/leads/{id}:qualify` | set qualification posture |
| `POST /api/v1/leads/{id}:assign` | assign owner |
| `POST /api/v1/leads/{id}:convert` | start conversion workflow |
| `POST /api/v1/leads/{id}:disqualify` | close lead with reason |

### Dependencies

| Dependency | Type | Behavior if unavailable |
|---|---|---|
| Tenant/Identity/Policy | required | block commands |
| CRM/Contact | optional until conversion | retain lead; conversion waits |
| Consent | required for nurture/outreach | capture continues; outreach blocked |
| Workflow | required for conversion and SLA | lead persists; long process waits/degrades |
| Integration Hub | optional by source | unavailable source stops; other capture paths continue |
| Analytics/AI scoring | optional | rules/manual qualification remains available |

### Extension points

- lead source adapters;
- validation and normalization rules;
- enrichment providers;
- deterministic and ML scoring providers;
- qualification frameworks;
- assignment strategies;
- nurture programs;
- conversion mappings;
- duplicate/match algorithms;
- lead workspace cards.

### Attachment behavior

- Can operate with local/manual capture and rules before external enrichment is added.
- Conversion uses public CRM/Contact/Opportunity commands; it never writes their tables.
- Disablement stops capture, drains conversion/nurture workflows, preserves lead history.

---

## 4.5 Contact Management

### Boundary

| Field | Definition |
|---|---|
| Capability ID | `contact-management` |
| Purpose | own people, communication points, affiliations, roles, identity matches, and relationship history |
| Owner | Customer Platform |
| Owns | Contact, ContactPoint, Affiliation, Role, Relationship, IdentityMatch, DuplicateCandidate |
| Does not own | account lifecycle, consent authority, lead qualification, user authentication identity |

### Inputs

| Input | Source | Required | Handling |
|---|---|---:|---|
| manual/API/import contact data | workspace/integration | yes | validate and normalize |
| account affiliation | CRM | optional | link through account reference |
| identity match candidate | Identity/matching extension | optional | create confidence-scored review |
| consent/preference event | Consent capability | optional | project eligibility; do not own consent |
| interactions/meetings | domain events | optional | update contact timeline projection |

### Outputs

- canonical contact and contact points;
- affiliations and relationships;
- duplicate/match review;
- communication point validation;
- channel eligibility projection from consent;
- contact lifecycle events.

Published events:

- `com.ciop.contact.created.v1`
- `com.ciop.contact.changed.v1`
- `com.ciop.contact.affiliation_changed.v1`
- `com.ciop.contact.match_proposed.v1`
- `com.ciop.contact.merge_requested.v1`
- `com.ciop.contact.merged.v1`

### APIs

| Method and path | Purpose |
|---|---|
| `POST /api/v1/contacts` | create contact |
| `GET /api/v1/contacts/{id}` | retrieve authorized contact |
| `PATCH /api/v1/contacts/{id}` | update contact |
| `POST /api/v1/contacts/{id}/contact-points` | add phone/email/address |
| `POST /api/v1/contacts/{id}/affiliations` | link account/institution |
| `POST /api/v1/contacts/{id}/relationships` | add person relationship |
| `POST /api/v1/contacts/{id}:validate` | validate communication points |
| `POST /api/v1/contacts/{id}:request-merge` | create merge workflow |
| `GET /api/v1/contacts/{id}/channel-eligibility` | read consent-derived projection |

### Dependencies

| Dependency | Type | Behavior if unavailable |
|---|---|---|
| Tenant/Identity/Policy | required | block protected commands |
| CRM | optional | standalone contact allowed; affiliation panel unavailable |
| Consent | optional for record management, required for communication | contact CRUD continues; eligibility unknown/blocked |
| Integration Hub | optional | local contacts continue; sync degrades |
| Audit/Evidence | required for merge | merge blocked if durable audit unavailable |

### Extension points

- custom contact field packs;
- address, email and phone validators;
- identity/entity matching;
- duplicate detection;
- affiliation and relationship types;
- regional data rules;
- profile enrichment providers;
- contact cards and timeline panels.

### Attachment behavior

- Contact Management can attach without full CRM, using external account references.
- CRM consumes contact events and APIs; it never owns or edits contact tables.
- Disablement preserves contact history and denies new writes.

---

## 4.6 Opportunity Management

### Boundary

| Field | Definition |
|---|---|
| Capability ID | `opportunity-management` |
| Purpose | manage pipeline, stages, stakeholders, products, value, probability, competition, risk, activities, and close outcome |
| Owner | Sales Platform |
| Owns | Opportunity, StageHistory, OpportunityStakeholder, ProductInterest, ValueSnapshot, Competition, Risk, CloseOutcome |
| Does not own | account/contact master, product/price catalog, proposal document, forecast roll-up |

### Inputs

| Input | Source | Required | Handling |
|---|---|---:|---|
| opportunity create/update command | sales workspace/API | yes | validate account, owner and version |
| converted lead reference | Lead Management | optional | preserve lineage |
| account/contact references | CRM/Contact | yes for normal sale | validate visibility and active references |
| product/offer/price references | Product Catalog/CPQ | optional until configured | store versioned references |
| activities and meetings | Activity/Calendar events | optional | update health/timeline |
| approval/stage rules | Policy/Workflow | required for governed transitions | block or start approval |

### Outputs

- opportunity state, pipeline and history;
- stage transition events;
- stakeholder and product interest;
- risk/health posture;
- proposal/CPQ workflow requests;
- won/lost handoff to onboarding/analytics.

Published events:

- `com.ciop.opportunity.created.v1`
- `com.ciop.opportunity.stage_changed.v1`
- `com.ciop.opportunity.value_changed.v1`
- `com.ciop.opportunity.risk_changed.v1`
- `com.ciop.opportunity.won.v1`
- `com.ciop.opportunity.lost.v1`

### APIs

| Method and path | Purpose |
|---|---|
| `POST /api/v1/opportunities` | create opportunity |
| `GET /api/v1/opportunities/{id}` | retrieve opportunity |
| `PATCH /api/v1/opportunities/{id}` | update allowed fields |
| `POST /api/v1/opportunities/{id}:change-stage` | governed stage transition |
| `POST /api/v1/opportunities/{id}/stakeholders` | add stakeholder reference |
| `POST /api/v1/opportunities/{id}/product-interests` | add product/offer reference |
| `POST /api/v1/opportunities/{id}:request-quote` | start CPQ process |
| `POST /api/v1/opportunities/{id}:request-proposal` | start proposal workflow |
| `POST /api/v1/opportunities/{id}:close` | record won/lost outcome |
| `GET /api/v1/opportunities/{id}/health` | read health/risk projection |

### Dependencies

| Dependency | Type | Behavior if unavailable |
|---|---|---|
| CRM/Contact | required for customer-linked opportunity | new customer-linked create blocked; existing data readable |
| Identity/Territory/Policy | required | ownership and stage actions fail closed |
| Lead | optional | opportunity may originate directly |
| Product Catalog/CPQ | optional for early-stage opportunity | pricing/configuration actions unavailable |
| Workflow | required for governed transitions and close handoff | action remains pending |
| Proposal | optional | pipeline continues without proposal generation |
| Analytics/Forecast | optional | transaction continues; projections stale |

### Extension points

- sales methodologies and stage models;
- required-stage-field validators;
- forecast category mappings;
- risk/health calculators;
- competition models;
- product configuration ports;
- approval rules;
- stakeholder maps;
- pipeline widgets and coaching panels.

### Attachment behavior

- Supports a minimal account-opportunity pipeline before CPQ/Proposal is installed.
- Optional capabilities register actions such as `request-quote` or `request-proposal`.
- Disablement blocks new changes and allows read-only historical pipeline access.

---

## 4.7 Proposal Management

### Boundary

| Field | Definition |
|---|---|
| Capability ID | `proposal-management` |
| Purpose | assemble, version, review, approve, render, deliver, sign, expire, and archive proposals and commercial agreements |
| Owner | Deal Desk and Legal Operations |
| Owns | Proposal, ProposalVersion, TermSelection, ApprovalReference, RenderedArtifactReference, Delivery, SignatureReference, Expiry |
| Does not own | opportunity truth, price calculation, product catalog, document bytes, user identity |

### Inputs

| Input | Source | Required | Handling |
|---|---|---:|---|
| opportunity/account/contact references | Opportunity/CRM/Contact | yes | snapshot required display/business data |
| quote/configuration/pricing result | CPQ/Artha | required for priced proposal | verify version and approval posture |
| template and clause versions | Document/Knowledge | yes | use immutable approved versions |
| discount/legal/brand policy | Authorization/Workflow | required | determine approval graph |
| delivery/signature account | Integration Hub | required for external send/sign | use secret reference, not raw credential |

### Outputs

- immutable proposal versions;
- review and approval tasks;
- rendered artifact reference and hash;
- delivery receipt;
- negotiation/revision state;
- signature status;
- accepted, rejected, expired, or withdrawn event.

Published events:

- `com.ciop.proposal.created.v1`
- `com.ciop.proposal.version_created.v1`
- `com.ciop.proposal.submitted_for_approval.v1`
- `com.ciop.proposal.approved.v1`
- `com.ciop.proposal.sent.v1`
- `com.ciop.proposal.accepted.v1`
- `com.ciop.proposal.expired.v1`
- `com.ciop.contract.signed.v1`

### APIs

| Method and path | Purpose |
|---|---|
| `POST /api/v1/proposals` | create proposal |
| `GET /api/v1/proposals/{id}` | retrieve proposal state |
| `POST /api/v1/proposals/{id}/versions` | create immutable version |
| `POST /api/v1/proposals/{id}:validate` | validate terms, references and readiness |
| `POST /api/v1/proposals/{id}:submit-for-approval` | start approval workflow |
| `POST /api/v1/proposals/{id}:render` | render approved version |
| `POST /api/v1/proposals/{id}:send` | deliver approved version |
| `POST /api/v1/proposals/{id}:withdraw` | withdraw where allowed |
| `POST /api/v1/proposals/{id}:record-signature` | register signature receipt |
| `GET /api/v1/proposals/{id}/evidence` | retrieve governed evidence references |

### Dependencies

| Dependency | Type | Behavior if unavailable |
|---|---|---|
| Opportunity/CRM/Contact | required | creation/refresh blocked |
| Document Management | required | render and artifact access unavailable |
| CPQ/Artha | optional for non-priced document; required for priced proposal | priced version blocked |
| Workflow/Authorization | required for governed approval/send | action pending/blocked |
| Integration Hub | optional until send/sign | drafting continues; external action unavailable |
| Audit/Evidence | required for approval/send/sign | high-impact action blocked |

### Extension points

- proposal templates and section providers;
- renderers;
- clause libraries;
- CPQ/pricing adapters;
- approval matrices;
- signature providers;
- delivery providers;
- negotiation workflows;
- term validators;
- customer portal views.

### Attachment behavior

- Can attach to an existing Opportunity/CRM implementation through APIs.
- Uses Document Management for bytes and versions; keeps proposal-specific version state.
- Disablement drains approval/send/sign workflows and preserves immutable versions.

---

## 4.8 Calendar and Meetings

### Boundary

| Field | Definition |
|---|---|
| Capability ID | `calendar-meetings` |
| Purpose | coordinate availability, scheduling, invitations, conferencing, meeting context, consented recordings, outcomes, and action items |
| Owner | Commercial Productivity |
| Owns | Meeting, ParticipantReference, AvailabilityRequest, ProviderEventReference, RecordingConsentReference, MeetingOutcome, ActionItemReference |
| Does not own | provider credentials, contact master, opportunity state, task source of truth, transcript knowledge publication |

### Inputs

| Input | Source | Required | Handling |
|---|---|---:|---|
| organizers and participants | Identity/Contact | yes | validate visibility and communication point |
| related account/opportunity/campaign/case | domain capability | optional | store typed reference |
| provider availability/events | Calendar connector | optional for local/manual mode | map provider IDs and versions |
| timezone and scheduling policy | Tenant/Policy | yes | normalize and enforce working rules |
| recording/transcription consent | Consent/Policy | required when used | block recording when absent |
| notes/transcript | Voice/provider/user | optional | classify and route for approval |

### Outputs

- meeting and provider event reference;
- proposed times and invitations;
- agenda/context pack;
- approved notes/summary;
- action-item commands;
- meeting lifecycle events and evidence.

Published events:

- `com.ciop.meeting.created.v1`
- `com.ciop.meeting.scheduled.v1`
- `com.ciop.meeting.rescheduled.v1`
- `com.ciop.meeting.cancelled.v1`
- `com.ciop.meeting.completed.v1`
- `com.ciop.meeting.summary_approved.v1`
- `com.ciop.meeting.action_item_created.v1`

### APIs

| Method and path | Purpose |
|---|---|
| `POST /api/v1/meetings` | create meeting |
| `GET /api/v1/meetings/{id}` | retrieve meeting |
| `PATCH /api/v1/meetings/{id}` | update meeting |
| `POST /api/v1/meetings:find-times` | find compatible availability |
| `POST /api/v1/meetings/{id}:schedule` | schedule provider event |
| `POST /api/v1/meetings/{id}:send-invites` | send invitations |
| `POST /api/v1/meetings/{id}:reschedule` | update schedule |
| `POST /api/v1/meetings/{id}:complete` | record outcome |
| `POST /api/v1/meetings/{id}/notes` | add notes/transcript reference |
| `POST /api/v1/meetings/{id}/action-items` | create task commands |

### Dependencies

| Dependency | Type | Behavior if unavailable |
|---|---|---|
| Identity/Contact | required | participant-based actions blocked |
| Calendar/Conferencing connector | optional for manual mode | local meeting record continues; provider sync degraded |
| Notification | optional for manual mode | invitations remain pending/alternate delivery |
| Consent/Policy | required for recording/transcription | recording blocked |
| Task capability | optional | action items retained as references until task service available |
| Knowledge/AI | optional | no generated context/summary |

### Extension points

- calendar provider adapters;
- conferencing providers;
- scheduling algorithms;
- room/resource providers;
- transcription and diarization;
- meeting templates;
- summary/approval workflows;
- coaching analysis;
- post-meeting playbooks;
- task handoff mappings.

### Attachment behavior

- Supports manual/local meetings without provider connector.
- Provider adapters attach independently.
- Disabling stops new scheduling and sync; historical meetings remain readable.

---

## 4.9 AI Assistant Panel

### Boundary

| Field | Definition |
|---|---|
| Capability ID | `ai-assistant-panel` |
| Purpose | provide contextual, grounded commercial assistance without owning business state or approval authority |
| Owner | Commercial AI Experience |
| Owns | AssistantSession, MessageReference, Recommendation, Draft, Citation, ToolInvocationReference, EvaluationResult |
| Does not own | domain records, policy, approval, model credentials, knowledge source content |

### Inputs

| Input | Source | Required | Handling |
|---|---|---:|---|
| user question/request | workspace | yes | classify intent and requested action |
| workspace/record context references | workspace/BFF | optional | re-authorize before retrieval |
| authorized knowledge and domain projections | Search/Knowledge/domain APIs | optional by task | cite source/version |
| model/tool/prompt policy | Commercial AI Gateway | yes | select allowed provider/model/tools |
| actor, tenant, purpose and data classification | Identity/Policy | yes | filter retrieval and tool access |

### Outputs

- grounded answer with citations;
- recommendation with rationale, confidence, assumptions, and source references;
- draft content or draft domain command;
- tool invocation receipt;
- evaluation/safety result;
- AI evidence reference;
- normal domain command request when user applies a suggestion.

Published events:

- `com.ciop.ai.session_started.v1`
- `com.ciop.ai.recommendation_created.v1`
- `com.ciop.ai.draft_created.v1`
- `com.ciop.ai.recommendation_applied.v1`
- `com.ciop.ai.recommendation_rejected.v1`
- `com.ciop.ai.safety_blocked.v1`
- `com.ciop.ai.evaluation_completed.v1`

### APIs

| Method and path | Purpose |
|---|---|
| `POST /api/v1/assistant/sessions` | create assistant session |
| `POST /api/v1/assistant/sessions/{id}/messages` | submit message |
| `GET /api/v1/assistant/sessions/{id}` | retrieve authorized session history |
| `POST /api/v1/assistant/drafts:validate` | validate structured draft |
| `POST /api/v1/assistant/recommendations/{id}:apply` | create normal domain command |
| `POST /api/v1/assistant/recommendations/{id}:reject` | record feedback |
| `GET /api/v1/assistant/recommendations/{id}/evidence` | retrieve citations/evidence |

`apply` never writes domain state directly. It returns or submits a normal command that
is re-authenticated, re-authorized, validated, audited, and approved.

### Dependencies

| Dependency | Type | Behavior if unavailable |
|---|---|---|
| Commercial AI Gateway | required | assistant unavailable; rest of platform unaffected |
| Identity/Policy | required | fail closed |
| Search/Knowledge | optional by skill | answer may be unavailable or explicitly ungrounded/blocked |
| Domain read APIs | optional by workspace skill | only generic assistance available |
| Evidence/Evaluation | required for governed AI actions | application of recommendation blocked |
| Agentic Fabric/tools | optional | tool-based skills unavailable |

### Extension points

- model providers;
- prompt packs;
- workspace skills;
- domain read tools;
- bounded action tools;
- retrieval sources;
- output schemas/validators;
- safety filters;
- evaluation suites;
- feedback and experiment providers.

### Attachment behavior

- Entire capability can be disabled per tenant without affecting normal platform use.
- Skills attach independently and declare tools, data classes, scopes, and evidence.
- Model/provider replacement occurs behind the Commercial AI Gateway contract.

---

## 4.10 Analytics

### Boundary

| Field | Definition |
|---|---|
| Capability ID | `analytics` |
| Purpose | provide governed metrics, operational projections, trends, funnels, cohorts, forecasts, alerts, dashboards, and exports |
| Owner | Data and Intelligence |
| Owns | MetricDefinition, DimensionDefinition, ProjectionDefinition, DashboardDefinition, DatasetPublication, FreshnessState, Anomaly, ExportJob |
| Does not own | operational domain records, domain decisions, provider source data, executive action truth |

### Inputs

| Input | Source | Required | Handling |
|---|---|---:|---|
| versioned domain events | all capabilities/Event Bus | yes for operational analytics | validate contract and deduplicate |
| CDC or batch extracts | approved storage/integration | optional | governed ingestion with lineage |
| semantic metric definitions | data stewards | yes | version and approve |
| connector performance events | Integration Layer | optional | build freshness/delivery metrics |
| external benchmark/reference data | Integration | optional | classify and record provenance |

### Outputs

- workspace projections;
- metric values with definition/version/grain/freshness;
- dashboards and data products;
- anomaly and threshold events;
- forecast snapshots;
- governed export artifacts;
- reconciliation and freshness reports.

Published events:

- `com.ciop.analytics.projection_refreshed.v1`
- `com.ciop.analytics.metric_published.v1`
- `com.ciop.analytics.anomaly_detected.v1`
- `com.ciop.analytics.freshness_degraded.v1`
- `com.ciop.analytics.export_completed.v1`

### APIs

| Method and path | Purpose |
|---|---|
| `GET /api/v1/analytics/metrics/{metric_id}` | read metric and definition |
| `POST /api/v1/analytics/queries` | run governed analytical query |
| `GET /api/v1/analytics/dashboards/{id}` | retrieve dashboard definition/data |
| `GET /api/v1/analytics/projections/{name}` | read operational projection |
| `GET /api/v1/analytics/freshness` | read data freshness |
| `POST /api/v1/analytics/exports` | start governed export |
| `GET /api/v1/analytics/exports/{id}` | retrieve export status/reference |
| `GET /api/v1/analytics/anomalies` | list authorized anomalies |

### Dependencies

| Dependency | Type | Behavior if unavailable |
|---|---|---|
| Event Bus/data ingestion | required for current projections | freshness degrades; existing results labeled stale |
| Warehouse/lakehouse | required for historical analytics | operational projections may continue |
| Identity/Authorization | required | queries/exports fail closed |
| Data Governance | required for publication/export | ungoverned dataset not exposed |
| Observability | required for pipeline health | data may process, but readiness degrades |
| Domain capabilities | event contracts only | producer outages reflected as freshness gaps |

### Extension points

- metric and dimension packs;
- projection builders;
- warehouse/BI adapters;
- dashboard widgets;
- anomaly detectors;
- forecast providers;
- attribution models;
- natural-language query;
- export formats;
- external benchmark adapters.

### Attachment behavior

- Domain capabilities continue operating without Analytics.
- Analytics attaches through events/CDC and never requires cross-domain table writes.
- Disabling stops new query/export work; operational modules continue and event retention
  allows later rebuild.

---

## 4.11 Document Management

### Boundary

| Field | Definition |
|---|---|
| Capability ID | `document-management` |
| Purpose | securely store, classify, version, scan, search, share, render, retain, hold, archive, and dispose of commercial documents and media |
| Owner | Content and Records Platform |
| Owns | DocumentMetadata, DocumentVersion, ObjectReference, Classification, AccessGrantReference, RetentionState, LegalHold, ScanResult, RenditionReference |
| Does not own | proposal/campaign/business lifecycle, object-store credentials, knowledge publication state, signature business decision |

### Inputs

| Input | Source | Required | Handling |
|---|---|---:|---|
| file upload/generated bytes/provider file | user/domain/integration | yes | stage, hash, scan, classify |
| document type and owning record reference | domain capability | yes | validate allowed link |
| classification and retention policy | Data Governance/Policy | yes | apply at version creation |
| template/render request | Proposal/Content capability | optional | produce rendition from immutable inputs |
| legal hold or disposal command | legal/records workflow | optional | governed action with evidence |

### Outputs

- document metadata and immutable versions;
- signed upload/download references;
- malware/DLP/classification status;
- renditions and extracted text;
- searchable index/knowledge chunks where approved;
- retention, hold, archival, and disposal events;
- artifact hashes and evidence.

Published events:

- `com.ciop.document.created.v1`
- `com.ciop.document.version_created.v1`
- `com.ciop.document.scan_completed.v1`
- `com.ciop.document.classified.v1`
- `com.ciop.document.published.v1`
- `com.ciop.document.legal_hold_applied.v1`
- `com.ciop.document.archived.v1`
- `com.ciop.document.disposed.v1`

### APIs

| Method and path | Purpose |
|---|---|
| `POST /api/v1/documents` | create metadata/upload session |
| `POST /api/v1/documents/{id}/versions` | create immutable version |
| `GET /api/v1/documents/{id}` | retrieve metadata |
| `GET /api/v1/documents/{id}/versions/{version}` | retrieve version metadata/download reference |
| `POST /api/v1/documents/{id}:classify` | set/review classification |
| `POST /api/v1/documents/{id}:render` | create rendition |
| `POST /api/v1/documents/{id}:publish` | mark approved version publishable |
| `POST /api/v1/documents/{id}:legal-hold` | apply legal hold |
| `POST /api/v1/documents/{id}:archive` | archive by policy |
| `POST /api/v1/documents/{id}:dispose` | governed disposal |

### Dependencies

| Dependency | Type | Behavior if unavailable |
|---|---|---|
| Object Storage | required | upload/download unavailable; metadata operations limited |
| Identity/Authorization | required | fail closed |
| Malware/DLP scanner | required before publication/download by policy | object quarantined |
| Data Governance/Retention | required | creation may use safe default; publication/disposal blocked if policy unresolved |
| Search/Knowledge indexing | optional | document available by direct reference; discovery stale |
| Audit/Evidence | required for publish/share/hold/dispose | governed action blocked |
| Signature/renderer providers | optional | corresponding extension unavailable |

### Extension points

- object-storage providers;
- malware/DLP scanners;
- metadata extractors;
- OCR and text extraction;
- renderers and converters;
- signature providers;
- classification engines;
- retention policies;
- document-type schemas;
- knowledge indexers;
- watermark/redaction providers.

### Attachment behavior

- Capabilities store document references, never local filesystem paths or raw object-store
  credentials.
- Storage, scanner, renderer, and indexer adapters can be replaced independently.
- Disablement prevents new uploads/publications, drains scans/renders, and preserves
  governed access to historical documents.

---

# 5. Cross-Capability Dependency Model

## 5.1 Dependency types

| Type | Meaning | Enablement rule |
|---|---|---|
| Required platform dependency | identity, tenant, policy, audit, storage needed for safe operation | capability cannot become ready without it |
| Required domain dependency | capability cannot fulfill its core purpose without another domain contract | installer requires compatible capability or external adapter |
| Optional domain dependency | adds a feature/action but not core operation | capability starts with feature unavailable |
| Extension dependency | provider/strategy implementation behind an extension point | install independently; health scoped to extension |
| Event-only dependency | consumes published facts; no synchronous availability requirement | lag/freshness reported; producer outage does not crash consumer |

## 5.2 Required dependency graph

```text
Contact Management --------+
                            +--> CRM
CRM + Contact + Lead ------> Opportunity Management
Opportunity + Documents ---> Proposal Management
Campaign + Documents ------> Social Publishing
Campaign/CRM --------------> Lead Management
Identity/Contact ----------> Calendar and Meetings
Event Bus/Warehouse -------> Analytics
AI Gateway ----------------> AI Assistant Panel
Object Storage ------------> Document Management
```

The graph is directional. A producer never imports the consumer or writes its data.

## 5.3 Optional feature registration

Examples:

- Social Publishing registers `social` as a Campaign channel.
- Proposal Management registers `request-proposal` on Opportunity.
- Calendar registers `schedule-meeting` on CRM/Opportunity workspaces.
- AI skills register assistant tools/panels through declared scopes.
- Analytics registers widgets and projections, not write commands.
- Document Management registers record attachments and document panels.

Registration is metadata-driven and removable.

---

# 6. Capability Interaction Rules

1. Capabilities expose commands, queries, events, and UI metadata, not storage.
2. One capability may reject its own command synchronously.
3. It may not roll back another capability's committed transaction.
4. Multi-capability processes use workflow and compensation.
5. Events are immutable facts; corrections are new events.
6. Consumers are idempotent and tolerate unknown optional fields.
7. Public contracts use semantic versions and deprecation windows.
8. Extension points cannot grant authority beyond manifest scopes.
9. Optional dependency failure degrades only the associated feature.
10. Every capability can be disabled per tenant.
11. Disablement drains workflows and preserves history.
12. Historical references remain resolvable or explicitly tombstoned.
13. AI never becomes a hidden write path.
14. Analytics and search are projections, not sources of truth.
15. Audit/evidence obligations cannot be disabled by a capability.

# 7. Attachability Acceptance Tests

Every capability must pass:

| Test | Required proof |
|---|---|
| Clean install | manifest validates; schema/migrations apply; routes/events register |
| Dependency validation | incompatible/missing required dependency fails before execution |
| Tenant enablement | one tenant can enable without enabling another |
| Permission isolation | undeclared scope is denied |
| Data isolation | no cross-tenant or cross-capability table access |
| Contract test | APIs/events conform to published schema |
| Idempotency | repeated command/event does not duplicate state |
| Optional dependency loss | capability enters documented degraded mode |
| Required dependency loss | readiness fails or protected action blocks safely |
| Upgrade | in-flight workflow and stored data remain compatible |
| Drain | new work stops; existing durable work completes or pauses safely |
| Disable | unrelated capabilities continue |
| Removal | history/evidence remains resolvable |
| Replay/recovery | interrupted work resumes without repeating unsafe effects |
| Observability | health, metrics, traces, errors, version and dependency status visible |

# 8. Deployment Modes

| Mode | Appropriate use | Isolation |
|---|---|---|
| In-process module | trusted first-party capability in modular monolith | package/schema boundaries |
| Embedded module | SETU/BHIV host with shared runtime contract | host adapter and scoped token |
| Remote capability service | independent team, scale, residency, or third-party code | process/network/data isolation |
| Sandboxed function/WASM | narrow deterministic transform or validator | CPU, memory, time, network restrictions |
| Configuration-only | fields, templates, workflows, policy packs, metrics | no executable extension code |

The same capability contract applies across modes. Changing deployment mode does not
change its business API or events.
