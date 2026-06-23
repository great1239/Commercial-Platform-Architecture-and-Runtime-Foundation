# Architecture Diagram Catalog

## 1. Purpose and notation

This catalog consolidates the requested architecture visuals as renderer-independent,
low-fidelity text diagrams. The detailed chapters remain authoritative for behavior,
ownership, security, failure handling, and acceptance criteria.

```text
->  synchronous call, command or directional handoff
=>  asynchronous event, queue or durable workflow
|   containment, composition or relationship
[]  system, capability, panel or state
```

# 2. High-Level Architecture Diagrams

## 2.1 Logical platform architecture

```text
+----------------------------------------------------------------------------------+
| EXPERIENCE                                                                        |
| Executive | Sales | CRM | Campaign | Outreach | Knowledge | Partner | Operations |
+----------------------------------------+-----------------------------------------+
                                         |
                                         v
+----------------------------------------------------------------------------------+
| EDGE AND API                                                                      |
| CDN/WAF | API Gateway | Authentication | Authorization | BFF | Rate Limits        |
+----------------------------------------+-----------------------------------------+
                                         |
                                         v
+----------------------+----------------------+----------------------+--------------+
| COMMERCIAL DOMAIN    | AUTOMATION           | INTEGRATION          | AI           |
| CRM / Leads          | Workflow             | SETU / ERP           | AI Gateway   |
| Opportunities        | Approvals            | Productivity         | Retrieval    |
| Proposals            | Schedules             | Social / Voice       | Drafting     |
| Campaigns / Outreach | Notifications         | Webhooks / Adapters  | Analysis     |
+----------+-----------+----------+-----------+----------+-----------+------+-------+
           |                      |                      |                  |
           +----------------------+----------------------+------------------+
                                  |
                                  v
+----------------------------------------------------------------------------------+
| DATA AND TRUST                                                                    |
| PostgreSQL | Events | Redis | Objects | Search | Analytics | Audit | Evidence      |
+----------------------------------------------------------------------------------+
| CONTROL AND OPERATIONS                                                            |
| Tenant Config | Capability Registry | Secrets | Observability | Release | Recovery  |
+----------------------------------------------------------------------------------+
```

## 2.2 Production runtime architecture

```text
Users / SETU / external providers
              |
              v
      [DNS / CDN / WAF]
              |
              v
 [Workspace Web / API Gateway]
              |
      +-------+--------+
      |                |
      v                v
[BFF / APIs]     [Webhook Inbox]
      |                |
      +-------+--------+
              |
              v
 [Commercial Domain Runtime]
      |        |         |
      v        v         v
 PostgreSQL  Outbox    Object/Search
              |
              v
         Event Broker
      +-------+---------+----------------+
      |                 |                |
      v                 v                v
 Domain Workers   Workflow Workers   Connector Workers
      |                 |                |
      +-----------------+----------------+
                        |
                        v
          Audit / Evidence / Telemetry
```

## 2.3 Deployment portability architecture

```text
One signed, contract-compatible platform release
                         |
       +-----------------+-------------------+
       |                 |                   |
       v                 v                   v
     SaaS            Enterprise         Government
 regional cells     dedicated cell     sovereign cell
       |                 |                   |
       +-----------------+-------------------+
                         |
       +-----------------+-------------------+
       |                 |                   |
       v                 v                   v
 On-Premises        Hybrid Cloud         Air-Gapped
 customer runtime   cloud/local split    fully local

Same domain APIs, events, workflows, authorization and audit contracts
Different infrastructure bindings, isolation, connectivity and operations
```

# 3. Module Interaction Diagrams

## 3.1 Commercial lifecycle interaction

```text
[Contact Management]
          |
          v
   [Lead Management] -----> [Campaign Management]
          |                         |
          v                         v
[Opportunity Management] <---- [Outreach]
          |
          +-----> [Calendar and Meetings]
          |
          v
 [Proposal Management] <----- [Document Management]
          |
          v
   [Won / Lost Outcome]
          |
          v
      [Analytics]

[CRM] supplies account and relationship context across the lifecycle.
[AI Assistant] reads authorized context and returns recommendations or drafts only.
```

## 3.2 Campaign, publishing and engagement interaction

```text
[Marketing Workspace]
          |
          v
[Campaign Management]
   |      |       |
   |      |       +-----> [Audience / Consent Validation]
   |      |
   |      +-------------> [Social Publishing]
   |                         | LinkedIn
   |                         | Instagram
   |                         | YouTube
   |
   +---------------------> [Outreach]
                              | Email
                              | WhatsApp
                              | Voice
                              v
                       [Replies / Engagement]
                              |
                              v
                      [Lead / CRM / Analytics]
```

## 3.3 Governed module interaction

```text
Capability requests consequential action
                  |
                  v
        [Authorization Policy]
                  |
          approval required?
            /           \
          no             yes
          |               |
          |               v
          |        [Workflow Engine]
          |               |
          |        [Human Approval]
          |               |
          +-------+-------+
                  |
                  v
        [Owning Domain Module]
                  |
          transaction + outbox
                  |
                  v
        [Events / Integrations]
                  |
                  v
     [Audit / Evidence / Projection]
```

# 4. API Flow Diagrams

## 4.1 Synchronous query flow

```text
Operator
  -> Workspace
  -> BFF
  -> API Gateway
  -> authenticate token and bind tenant
  -> authorize query and fields
  -> capability read API
  -> tenant-filtered projection/cache/database
  -> response with freshness and contract version
  -> Workspace
```

No query path reads another capability's private tables.

## 4.2 Governed command and approval flow

```text
Operator
  -> Workspace command
  -> BFF and API Gateway
  -> authentication
  -> authorization, consent and policy
  -> approval required?
       no  -> capability command
       yes -> durable approval workflow
                -> approved -> capability command
                -> rejected -> structured rejection
  -> validate record version and idempotency key
  -> commit domain state and outbox event atomically
  => publish event
  -> return result or operation ID
  -> audit receipt and refreshed workspace projection
```

## 4.3 Event and integration flow

```text
Domain transaction
  -> transactional outbox
  => event broker
  => integration workflow
  -> connector authorization and rate limit
  -> external provider
  -> provider receipt
  -> audit/evidence
  => domain status event
  => workspace projection refresh

External provider
  -> signed webhook
  -> durable inbox and duplicate detection
  -> schema validation and canonical mapping
  => authorized domain command or projection update
```

## 4.4 AI assistance flow

```text
Operator question or drafting request
  -> Workspace AI panel
  -> AI Gateway
  -> authorize actor, tenant, purpose and tools
  -> retrieve permission-filtered knowledge and records
  -> model invocation
  -> citation, safety and output validation
  -> recommendation / summary / draft
  -> human review
  -> optional normal governed command path
```

The model cannot directly approve, publish, send, export, install, or change business
state.

# 5. Workspace Wireframes - Low Fidelity

## 5.1 Common workspace shell

```text
+----------------------------------------------------------------------------------+
| Tenant | Workspace | Scope | Period | Search | Alerts | Help | Actor              |
+--------------------+--------------------------------------+----------------------+
| Views and filters  | Decision canvas                      | Context inspector    |
| saved views        | signals / exceptions / work queue    | selected record      |
| teams / segments   | records / timeline / approvals       | evidence / history   |
| navigation         | collaboration                        | AI assistant         |
+--------------------+--------------------------------------+----------------------+
| Allowed commands | approval | freshness | confidence | audit receipt            |
+----------------------------------------------------------------------------------+
```

## 5.2 Executive Command Center

```text
+----------------------------------------------------------------------------------+
| EXECUTIVE COMMAND CENTER | Enterprise | Quarter | Freshness and confidence        |
+----------------------+--------------------------------------+--------------------+
| Strategic signals    | Exceptions requiring decision        | Executive brief    |
| forecast / growth    | impact / owner / deadline / evidence | citations          |
| retention / risk     | intervention and approval queue      | scenarios          |
+----------------------+--------------------------------------+--------------------+
| Trajectory and portfolio | Decision log | Executive commands                     |
+----------------------------------------------------------------------------------+
```

## 5.3 Sales Workspace

```text
+----------------------------------------------------------------------------------+
| SALES WORKSPACE | My book | Team | Quarter                                      |
+----------------------+--------------------------------------+--------------------+
| My day and queues    | Priority pipeline / opportunity room | Account context    |
| leads / follow-ups   | stage / value / risk / next action   | people / evidence  |
| approvals / meetings | meetings / proposals / forecast      | AI sales assistant |
+----------------------+--------------------------------------+--------------------+
| Log | Schedule | Advance | Request proposal | Escalate                            |
+----------------------------------------------------------------------------------+
```

## 5.4 CRM Workspace

```text
+----------------------------------------------------------------------------------+
| CRM WORKSPACE | Data quality | Duplicate queue | Source freshness                |
+----------------------+--------------------------------------+--------------------+
| Stewardship queues   | Customer graph and record projection | Source inspector   |
| duplicate / consent  | account / contact / relationships    | lineage / history  |
| ownership / privacy  | merge comparison                     | AI match suggestion|
+----------------------+--------------------------------------+--------------------+
| Correct | Assign | Request merge | Quarantine | Governed export                  |
+----------------------------------------------------------------------------------+
```

## 5.5 Campaign Workspace

```text
+----------------------------------------------------------------------------------+
| CAMPAIGN WORKSPACE | Draft > Review > Approved > Scheduled > Active > Closed     |
+----------------------+--------------------------------------+--------------------+
| Portfolio and queue  | Plan / audience / assets / schedule  | Readiness/approval |
| drafts / risk / SLA  | performance / spend / experiments    | policy / evidence  |
| channel health       |                                      | AI campaign critic |
+----------------------+--------------------------------------+--------------------+
| Validate | Submit approval | Schedule | Activate | Pause                         |
+----------------------------------------------------------------------------------+
```

## 5.6 Outreach Workspace

```text
+----------------------------------------------------------------------------------+
| OUTREACH WORKSPACE | Due now | Replies | Blocked | Channel health                |
+----------------------+--------------------------------------+--------------------+
| Sequence queues      | Conversation and governed composer    | Contact context    |
| due / waiting / error| timeline / draft / delivery state     | consent / account  |
| handoff / escalation |                                      | AI assistance      |
+----------------------+--------------------------------------+--------------------+
| Edit | Request review | Send | Skip | Stop sequence                              |
+----------------------------------------------------------------------------------+
```

## 5.7 Marketing Workspace

```text
+----------------------------------------------------------------------------------+
| MARKETING WORKSPACE | Portfolio | Funnel | Audience | Period                     |
+----------------------+--------------------------------------+--------------------+
| Portfolio decisions  | Funnel / content / channel analysis   | Assumptions        |
| risks / gaps / plans | experiments / campaign contribution   | evidence / AI      |
| budget variance      |                                      | decision history   |
+----------------------+--------------------------------------+--------------------+
| Create initiative | Assign brief | Propose budget | Publish decision             |
+----------------------------------------------------------------------------------+
```

## 5.8 Knowledge Workspace

```text
+----------------------------------------------------------------------------------+
| KNOWLEDGE WORKSPACE | Published | Stale | Conflicts | Review SLA                 |
+----------------------+--------------------------------------+--------------------+
| Collections/queues   | Search / content editor / versions    | Governance         |
| review / stale / hold| sources / citations / usage           | owner / access     |
| access requests      | AI retrieval test                     | classification     |
+----------------------+--------------------------------------+--------------------+
| Save | Request review | Publish | Supersede | Retire | Legal hold                |
+----------------------------------------------------------------------------------+
```

## 5.9 Partner Workspace

```text
+----------------------------------------------------------------------------------+
| PARTNER WORKSPACE | Partner | Region | Tier | Shared/Internal view               |
+----------------------+--------------------------------------+--------------------+
| Registration queues  | Joint pipeline and co-sell actions    | Partner context    |
| claims / enablement  | campaigns / funds / certifications    | access / evidence  |
| overlap disputes     |                                      | AI partner brief   |
+----------------------+--------------------------------------+--------------------+
| Register | Review | Assign co-sell owner | Submit claim | Suspend access          |
+----------------------------------------------------------------------------------+
```

## 5.10 University Workspace

```text
+----------------------------------------------------------------------------------+
| UNIVERSITY WORKSPACE | Institution | Program | Cycle | Region                    |
+----------------------+--------------------------------------+--------------------+
| Engagement queues    | Institution timeline / events / plans | Stakeholders       |
| follow-up / documents| programs / partnership progression    | consent / evidence |
| inquiries / approvals|                                      | AI institution brief|
+----------------------+--------------------------------------+--------------------+
| Assign | Schedule event | Match program | Advance partnership                   |
+----------------------------------------------------------------------------------+
```

## 5.11 Government Workspace

```text
+----------------------------------------------------------------------------------+
| GOVERNMENT WORKSPACE | CLASSIFICATION | Jurisdiction | Program/Case | Purpose     |
+----------------------+--------------------------------------+--------------------+
| Governed work queues | Program or case posture and timeline  | Policy/evidence    |
| intake / review / SLA| records / approvals / determinations  | access / retention |
| release / legal hold |                                      | cited AI or disabled|
+----------------------+--------------------------------------+--------------------+
| Assign | Request evidence | Submit review | Controlled release | Close/retain      |
+----------------------------------------------------------------------------------+
```

## 5.12 Operations Workspace

```text
+----------------------------------------------------------------------------------+
| OPERATIONS WORKSPACE | Platform state | Incidents | Change window                |
+----------------------+--------------------------------------+--------------------+
| Operational queues   | Service health / workflows / changes  | Incident context   |
| alerts / DLQ / expiry| connectors / tenants / recovery       | traces / runbooks  |
| backup / security    |                                      | AI incident summary|
+----------------------+--------------------------------------+--------------------+
| Acknowledge | Drain | Replay | Disable connector | Rollback | Restore              |
+----------------------------------------------------------------------------------+
```

## 6. Diagram-to-detail index

| Diagram category | Authoritative detailed document |
|---|---|
| High-level architecture | `02_OVERALL_SYSTEM_ARCHITECTURE.md` and `COMMERCIAL_PLATFORM_ARCHITECTURE_V1.md` |
| Module interactions | `03_MODULAR_CAPABILITY_ARCHITECTURE.md` |
| API and communication flows | `02_OVERALL_SYSTEM_ARCHITECTURE.md` and `10_API_EVENT_AND_PLUGIN_CONTRACTS.md` |
| Workspace wireframes | `04_WORKSPACE_ARCHITECTURE.md` |
| Production topology | `06_RUNTIME_ARCHITECTURE.md` |
| Deployment profiles | `07_DEPLOYMENT_BLUEPRINT.md` |
