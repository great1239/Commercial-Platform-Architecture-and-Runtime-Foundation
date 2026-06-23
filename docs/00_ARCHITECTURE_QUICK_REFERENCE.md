# Architecture Quick Reference

Use this document for the first review pass. It summarizes the platform in compact,
plain-text flows. The numbered documents contain the full contracts and edge cases.

## 1. Platform structure

```text
Standalone SaaS       SETU ERP module       BHIV capability host
       \                    |                       /
        +---------------- Experience ----------------+
        | Workspace shell, BFF, API gateway, identity |
        +--------------------+-------------------------+
                             |
        +---------------- Commercial core -------------+
        | CRM | Sales | Campaigns | Outreach | Documents|
        +-----------+------------------+---------------+
                    |                  |
             Automation          Integration
          workflows/approvals   connectors/webhooks
                    \                  /
                     +------ Data -----+
                     | DB/cache/search |
                     +--------+--------+
                              |
Governance / Audit / Evidence / Replay
```

Layer rule:

| Layer group | Owns |
|---|---|
| Experience | interaction and composition, not business truth |
| Domain backend | business invariants and canonical transactional records |
| Workflow | durable coordination and waiting |
| Integration | external provider state and mapping |
| Identity/policy | identity proof and action decisions |
| Notification | delivery attempts and receipts |
| Data | durable records and derived indexes |
| Audit | immutable action explanation |
| Observability | runtime health and performance |

## 2. Capability domains

| Domain | Module count | Representative modules |
|---|---:|---|
| Commercial foundation | 6 | tenant, identity, account, contact, consent, product/price |
| Demand and marketing | 8 | segment, audience, budget, campaign, content, social, outreach, attribution |
| Revenue and sales | 8 | lead, engagement, opportunity, territory, forecast, CPQ, contract, partner |
| Customer lifecycle | 6 | onboarding, success, support, renewal, voice of customer, meetings |
| Intelligence and productivity | 5 | tasks, knowledge, documents, analytics, executive command |
| Platform control and trust | 10 | workflow, notifications, integrations, search, AI, admin, plugins, evidence, operations, data governance |

See `01_PLATFORM_CAPABILITY_MAP.md` for the complete 43-module analysis.

## 3. Commercial lifecycle

```text
Campaign
   -> Engagement
      -> Lead
         -> Account + Contact
            -> Opportunity
               -> Proposal
                  -> Approval
                     -> Won
                        -> Onboarding
                           -> Customer Success
                              -> Renewal / Expansion
```

Continuous controls:

| Control | Applies to |
|---|---|
| Consent and policy | every outbound action |
| Workflow and approval | waits, SLAs, financial or public actions |
| Analytics | every stage transition |
| Evidence and replay | governed or irreversible actions |
| AI assistance | recommendations and drafts only |

## 4. Governed command

```text
User or workload
   -> versioned command
   -> authenticate actor and tenant
   -> authorize scope, purpose and consent
   -> approval required?
        yes -> create human task -> approved?
                 no  -> reject and record evidence
                 yes -> continue
        no  -> continue
   -> validate domain state and version
   -> commit business state + outbox atomically
   -> publish domain event
   -> store audit, evidence and provider receipt
```

Fail closed when authority, consent, approval, contract version, state version, lineage,
or artifact integrity is missing.

## 5. Integration delivery

```text
Domain transaction
   -> transactional outbox
   -> event bus
   -> durable connector workflow
   -> rate-limited provider worker
   -> external provider
   -> provider receipt
   -> evidence + domain status
```

Inbound path:

```text
Signed webhook
   -> durable webhook inbox
   -> duplicate check
   -> schema and signature validation
   -> event bus
   -> domain command or projection
```

Failure path:

```text
Transient failure       -> backoff and retry
Invalid mapping         -> review queue
Unknown remote outcome  -> provider lookup and reconciliation
Revoked authorization   -> suspend connector and preserve backlog
```

Email and Calendar are provider-neutral channel contracts. Google Workspace and
Microsoft 365 may implement those contracts alongside their document, drive, directory,
and collaboration services. This prevents duplicate synchronization and keeps provider
details outside commercial domain capabilities.

## 6. Workspace composition

```text
Workspace context
  tenant + role + scope + selected record
             |
             v
  +----------+-----------+-----------+-----------+
  | Signals  | Work queue| Main view | Context   |
  | KPIs     | tasks     | records   | evidence  |
  | risks    | approvals | timeline  | AI assist |
  +----------+-----------+-----------+-----------+
             |
             v
        Allowed commands
   re-authorized and audited
```

The workspace composes decisions. Domain modules still own the records.

Every workspace contribution declares its panel or queue contract, permissions,
classification, freshness, command controls, degraded behavior, telemetry, and optional
AI grounding. The shell may personalize placement, but mandatory risk, consent,
classification, approval, freshness, and evidence controls cannot be removed.

Command path:

```text
Operator command
  -> workspace BFF
  -> API authorization and policy
  -> domain capability or durable workflow
  -> audit receipt and projection update
  -> workspace queue, signal and context refresh
```

## 7. Tenant isolation

```text
1. Identity token        tenant + actor + attributes
2. Gateway               token tenant must match request tenant
3. Application           repository and command checks
4. Database              row/schema policy defaults deny
5. Cache and search      tenant-prefixed keys and mandatory filter
6. Events and objects    tenant envelope, ACL and object prefix
7. AI and observability  filtered retrieval and scoped exports
```

Rule: missing tenant context is rejected, never inferred.

## 8. Capability lifecycle

```text
Package
  -> discover metadata
  -> validate signature, contract, dependencies and migrations
  -> security and governance review
  -> administrator grants scopes
  -> enable for tenant
  -> health-gated operation
  -> drain before disable or upgrade
  -> preserve business and audit history
```

Execution choices:

| Mode | Use |
|---|---|
| In-process | trusted first-party code shipped with the platform |
| Remote service | preferred for third-party executable capabilities |
| Sandboxed transform | narrow deterministic transforms |
| Configuration only | fields, templates, policies and workflows |

Attachability rules:

```text
Capability owns its data
   -> exposes versioned APIs and events
   -> declares required and optional dependencies
   -> registers UI/actions through metadata
   -> degrades only affected optional features
   -> drains durable work before disablement
   -> preserves history after removal
```

## 9. Runtime recovery

```text
Work accepted durably
   -> workflow running
   -> checkpoint state and receipt
   -> failure?
        no  -> complete and record evidence
        yes -> classify:
                 transient       -> retry from checkpoint
                 remote unknown  -> reconcile before retry
                 integrity/auth  -> block and route to review
```

Operational signals:

- heartbeat and freshness;
- dependency compatibility and latency;
- queue backlog and worker saturation;
- connector freshness;
- evidence capture health;
- backup and restore proof.

Production runtime control:

```text
Signed release and configuration
  -> canary cell or tenant cohort
  -> health, SLO and business guardrails
  -> progressive rollout
  -> continue, pause, disable or restore

Module discovery reads metadata only.
Plugin code loads only after trust, compatibility, permission and migration checks.
```

## 10. Deployment profiles

| Profile | Isolation | Operations | External connectivity |
|---|---|---|---|
| SaaS | logical or regional cell | vendor managed | broad, policy controlled |
| Enterprise | dedicated data/cell | vendor or shared | private links and approved providers |
| Government | sovereign dedicated cell | accredited or shared | restricted egress |
| On-Premises | customer controlled | customer operated | local and approved external systems |
| Hybrid Cloud | cloud/local split | shared responsibility | outbound secure tunnel |
| Air-Gapped | fully local | accredited local team | signed offline exchange only |

Selection rule: use the least isolated profile that satisfies residency, classification,
connectivity, identity, key custody, operations, release, and recovery policy. The
deployment profile changes infrastructure bindings, not domain contracts.

## 11. Recommended reading

| Question | Document |
|---|---|
| What modules exist? | `01_PLATFORM_CAPABILITY_MAP.md` |
| How is the system layered? | `02_OVERALL_SYSTEM_ARCHITECTURE.md` |
| What does each capability consume and expose? | `03_MODULAR_CAPABILITY_ARCHITECTURE.md` |
| What do operators see? | `04_WORKSPACE_ARCHITECTURE.md` |
| How do external systems connect? | `05_INTEGRATION_ARCHITECTURE.md` |
| How does production operation work? | `06_RUNTIME_ARCHITECTURE.md` |
| How can it be deployed? | `07_DEPLOYMENT_BLUEPRINT.md` |
| Which stack is recommended? | `08_RECOMMENDED_TECHNOLOGY_STACK.md` |
| What remains uncertain? | `09_RISKS_AND_UNKNOWNS.md` |
| What are the API/event/plugin rules? | `10_API_EVENT_AND_PLUGIN_CONTRACTS.md` |
| Where are all requested diagrams and wireframes? | `12_ARCHITECTURE_DIAGRAM_CATALOG.md` |
| How does the submission meet the grading criteria? | `13_EVALUATION_CRITERIA_TRACEABILITY.md` |
