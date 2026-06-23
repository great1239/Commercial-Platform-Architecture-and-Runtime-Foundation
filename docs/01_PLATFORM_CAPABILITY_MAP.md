# 1. Platform Capability Map

## 1.1 What counts as a platform module

A module is a logical capability boundary with a clear business purpose, accountable
owner, owned data, decisions, contracts, events, policies, and operating measures.

A module does **not** automatically mean:

- a separate microservice;
- a separate database;
- a separate team on day one;
- a separately purchased product.

Several modules may ship inside one modular monolith while their ownership and contracts
remain distinct.

Create or preserve a separate module when at least one condition applies:

1. it owns a different source of truth;
2. it applies materially different business rules;
3. it has a distinct user group or operating cadence;
4. it needs independent policy, audit, security, or data-retention controls;
5. it integrates with a different external authority;
6. it scales or fails differently;
7. it can be enabled, replaced, or deployed independently.

## 1.2 Ownership definition

`Owner` is the team accountable for:

- domain language and business rules;
- API and event contracts;
- source-of-truth data and retention;
- permissions and approval actions;
- service levels and operational health;
- migrations and compatibility;
- module roadmap and deprecation.

Shared services such as Identity, Workflow, Governance, Evidence, and Observability support
domain owners but do not absorb domain authority.

## 1.3 Capability domains

| Domain | Modules | Purpose |
|---|---:|---|
| Commercial foundation | 6 | establish tenant, identity, customer, contact, consent, product, and price context |
| Demand and marketing | 8 | identify markets, build audiences, plan investment, create content, run campaigns, and measure demand |
| Revenue and sales | 8 | capture demand, execute selling, manage pipeline, configure offers, contract, forecast, and sell through partners |
| Customer lifecycle | 6 | onboard, support, retain, expand, and learn from customers |
| Intelligence and productivity | 5 | coordinate work, manage knowledge and records, measure performance, and support executive decisions |
| Platform control and trust | 10 | automate, integrate, search, assist with AI, administer, govern, observe, and manage data |
| **Total** | **43** | complete commercial platform capability model |

---

# 2. Required Assignment Matrix

The following tables provide the required definition for every proposed module:
Purpose, Owner, Dependencies, Expected users, and AI capabilities consumed.

## 2.1 Commercial foundation

| ID | Module | Purpose | Accountable owner | Primary dependencies | Expected users | AI capabilities consumed |
|---|---|---|---|---|---|---|
| F01 | Tenant and Organization Management | establish tenant identity, legal entities, business units, regions, operating calendars, locale, residency profile, and hierarchy | Platform Control | Identity, policy, licensing, configuration, audit | tenant admins, platform admins, enterprise architects, support | configuration explanation, hierarchy anomaly detection, setup assistance |
| F02 | Identity, Access and Delegation | authenticate workforce, customers, partners, and workloads; manage roles, attributes, delegation, MFA, and service identities | Identity and Security | Tenant Management, policy, audit, external IdPs | all users, security admins, tenant admins, integration admins | access explanation, unusual-access detection, role recommendation; never autonomous grant |
| F03 | Account and Customer 360 | own organizations, households, institutions, account hierarchy, ownership, lifecycle, and consolidated commercial context | Customer Platform | Tenant, Identity, Contact, Consent, Integrations, Analytics | sales, customer success, support, partner managers, executives | account summaries, entity resolution suggestions, relationship risk, next-best-action recommendations |
| F04 | Contact and Relationship Management | own people, roles, affiliations, influence, reporting relationships, communication points, and relationship history | Customer Platform | Account 360, Consent, Identity, Integrations | sales, marketing, customer success, support, partner teams, data stewards | duplicate suggestions, relationship extraction, missing-data detection, contact summaries |
| F05 | Consent, Preference and Privacy | own communication consent, lawful basis, purpose restrictions, channel preferences, suppression, privacy requests, and data-subject state | Privacy and Trust | Identity, Contact, Policy, Workflow, Evidence, Notifications | privacy officers, legal, marketers, outreach operators, support, customers | consent-language classification, policy explanation, request triage; no inferred consent |
| F06 | Product, Offer and Price Catalog | expose products, bundles, services, eligibility, price books, currencies, tax references, and commercial availability from Sampada/Artha or local catalogs | Commercial Product Platform | Sampada, Artha, Tenant, Integrations, Policy | sales, product marketing, finance, partners, proposal teams | offer matching, bundle suggestions, catalog search, pricing explanation; no unapproved price mutation |

## 2.2 Demand and marketing

| ID | Module | Purpose | Accountable owner | Primary dependencies | Expected users | AI capabilities consumed |
|---|---|---|---|---|---|---|
| M01 | Market, Segment and Portfolio Planning | define target markets, industries, personas, regions, objectives, positioning, and strategic portfolio priorities | Marketing Strategy | Analytics, Knowledge, Product Catalog, Tenant | CMO, strategy, product marketing, regional leaders | market synthesis, segment comparison, opportunity themes, scenario summaries |
| M02 | Audience and Segmentation | build governed static and dynamic audiences from customer, behavior, consent, product, and external criteria | Marketing Data Platform | Account 360, Contact, Consent, Analytics, Policy | campaign managers, growth teams, analysts, privacy reviewers | segment suggestions, look-alike recommendations, overlap explanation, bias and exclusion checks |
| M03 | Marketing Planning and Budget | manage annual/quarterly plans, goals, channel allocation, budget, commitments, spend, and variance | Marketing Operations | Market Planning, Campaigns, Artha, Analytics, Workflow | marketing leaders, finance, campaign managers, regional marketers | allocation scenarios, variance explanations, spend-risk alerts |
| M04 | Campaign and Journey Management | design, approve, schedule, activate, pause, and measure multi-step, multi-channel campaigns and customer journeys | Campaign Platform | Audience, Content, Consent, Outreach, Workflow, Integrations, Analytics | campaign managers, lifecycle marketers, approvers | journey suggestions, readiness review, anomaly detection, optimization recommendations |
| M05 | Content, Digital Asset and Brand Management | manage briefs, assets, templates, variants, rights, brand rules, localization, approvals, and reusable creative content | Content Platform | Documents, Knowledge, Workflow, Search, Campaigns | content teams, brand, legal, marketing, sales enablement | drafting, rewriting, localization, tagging, brand-rule checks, asset recommendations |
| M06 | Social Publishing and Community | plan, approve, schedule, publish, moderate, and measure content and community activity on social networks | Social and Community Platform | Campaigns, Content, Consent, Integrations, Workflow, Evidence | social managers, brand, community teams, approvers | copy variants, moderation classification, response drafts, trend summaries |
| M07 | Outreach and Sequence Management | coordinate personalized one-to-one and sequenced engagement across email, WhatsApp, voice, and approved social channels | Outreach Platform | Contact, Consent, Campaigns, Workflow, Integrations, Calendar | SDRs, partner teams, customer success, recruiters, outreach managers | message drafts, sequence recommendations, response classification, send-time suggestions |
| M08 | Attribution, Experimentation and Marketing Performance | define experiments and attribution models; connect spend and engagement to leads, opportunities, revenue, and retention | Marketing Intelligence | Campaigns, Audience, Analytics, Sales, Customer Success, Artha | analysts, growth teams, marketing leaders, finance | anomaly detection, attribution explanation, test interpretation, causal-analysis assistance |

## 2.3 Revenue and sales

| ID | Module | Purpose | Accountable owner | Primary dependencies | Expected users | AI capabilities consumed |
|---|---|---|---|---|---|---|
| R01 | Lead and Demand Capture | ingest, validate, deduplicate, enrich, score, qualify, route, nurture, reject, and convert commercial demand | Revenue Operations | Account, Contact, Consent, Campaigns, Integrations, Workflow | SDRs, marketing operations, partners, sales managers | enrichment suggestions, prioritization, score explanation, qualification assistance |
| R02 | Sales Engagement and Activity | manage calls, emails, tasks, notes, play execution, cadences, activities, and seller daily work | Sales Productivity | Account, Contact, Lead, Opportunity, Outreach, Calendar | SDRs, account executives, managers, assistants | call preparation, follow-up drafting, activity summarization, next-action recommendations |
| R03 | Opportunity and Pipeline Management | own opportunity lifecycle, stage, stakeholders, products, value, probability, risk, competition, and close outcome | Sales Platform | Account, Lead, Product Catalog, Activity, Workflow, Analytics | account executives, sales managers, solution teams, finance | opportunity summaries, risk detection, stage guidance, stakeholder analysis |
| R04 | Territory, Quota and Assignment | define territories, books of business, capacity, quotas, ownership, routing, and reassignment rules | Revenue Operations | Tenant hierarchy, Account, Lead, Identity, Analytics, Workflow | revenue operations, sales leadership, managers, administrators | territory balance analysis, assignment recommendations, coverage-gap detection |
| R05 | Forecasting and Revenue Intelligence | create seller, manager, and executive forecasts; explain changes, confidence, coverage, and scenario risk | Revenue Intelligence | Opportunity, Quota, Analytics, Activities, Product Catalog | sales leaders, finance, executives, revenue operations | forecast assistance, variance explanation, scenario modeling, risk clustering |
| R06 | Configure, Price and Quote (CPQ) | configure eligible solutions, apply price books, calculate discounts, taxes and terms, and route commercial exceptions | Commercial Operations | Product Catalog, Artha, Account, Opportunity, Policy, Workflow | sellers, solution consultants, deal desk, finance, partners | configuration assistance, option compatibility, discount rationale, error explanation |
| R07 | Proposal, Contract and E-Signature | generate, version, review, approve, deliver, negotiate, sign, expire, and archive proposals and commercial agreements | Deal Desk and Legal Operations | CPQ, Opportunity, Documents, Workflow, Identity, Integrations, Evidence | sales, deal desk, legal, finance, customer signers | proposal drafting, clause suggestions, comparison summaries, obligation extraction |
| R08 | Partner, Channel and Deal Registration | manage partners, tiers, certifications, referrals, deal registration, co-selling, conflicts, incentives, and partner pipeline | Partner Operations | Account, Contact, Opportunity, Product Catalog, Workflow, Analytics | channel managers, partners, alliance teams, finance | partner matching, enablement recommendations, conflict detection, co-sell summaries |

## 2.4 Customer lifecycle

| ID | Module | Purpose | Accountable owner | Primary dependencies | Expected users | AI capabilities consumed |
|---|---|---|---|---|---|---|
| C01 | Customer Onboarding and Implementation | convert won business into implementation plans, milestones, owners, dependencies, acceptance, training, and go-live | Implementation Operations | Contract, Account, Workflow, Tasks, Knowledge, Integrations | implementation managers, CSMs, customers, delivery teams | plan generation, risk detection, meeting summaries, dependency extraction |
| C02 | Customer Success and Adoption | manage success plans, objectives, health, adoption, value realization, risks, playbooks, and executive reviews | Customer Success | Account, Onboarding, Product signals, Knowledge, Analytics, Workflow | CSMs, success leaders, account teams, customers | health explanations, risk detection, playbook suggestions, review preparation |
| C03 | Support, Case and Escalation Management | receive, classify, prioritize, assign, resolve, communicate, escalate, and learn from customer issues | Customer Support | Account, Contact, Entitlements, Knowledge, Workflow, Notifications | support agents, engineers, customers, incident managers | classification, response drafts, knowledge retrieval, duplicate detection, escalation summary |
| C04 | Renewals, Retention and Expansion | manage renewal calendar, entitlements, churn risk, expansion signals, offers, negotiation, and handoff into opportunity/contract | Customer Success Operations | Contracts, Customer Success, Opportunity, Product Catalog, Analytics, Workflow | CSMs, renewal managers, sales, finance, executives | churn-risk explanation, expansion suggestions, renewal brief, scenario analysis |
| C05 | Voice of Customer and Experience Intelligence | collect feedback, surveys, interviews, complaints, sentiment, themes, journey pain points, and closed-loop actions | Customer Experience Intelligence / Dhriti | Contact, Support, Success, Campaigns, Analytics, Knowledge | CX teams, product, support, customer success, executives | theme extraction, sentiment, root-cause clustering, feedback summarization |
| C06 | Calendar, Meetings and Conversation Intelligence | manage scheduling, availability, invitations, conferencing, meeting context, notes, approved recordings, transcripts, and action items | Commercial Productivity | Identity, Contact, Opportunity, Integrations, Consent, Tasks, Knowledge | all commercial operators, customers, partners | agenda preparation, transcription, summaries, action extraction, coaching insights |

## 2.5 Intelligence and productivity

| ID | Module | Purpose | Accountable owner | Primary dependencies | Expected users | AI capabilities consumed |
|---|---|---|---|---|---|---|
| I01 | Task, Work Queue and SLA Management | provide personal/team tasks, queues, assignments, due dates, priorities, SLA clocks, dependencies, and completion evidence | Platform Productivity | Workflow, Identity, Notifications, all domain modules | all operators, managers, approvers, operations | priority suggestions, task summaries, workload balancing, overdue-risk detection |
| I02 | Knowledge and Sales Enablement | govern playbooks, product knowledge, policies, battlecards, training, FAQs, and contextual retrieval | Knowledge Platform / Hritik | Documents, Search, Identity, Product Catalog, Governance | sales, marketing, support, partners, customer success, AI assistants | grounded retrieval, summarization, answer generation, gap and conflict detection |
| I03 | Document and Records Management | store, version, classify, search, share, retain, place legal holds on, and dispose of commercial documents and records | Content and Records Platform | Object Storage, Search, Identity, Policy, Evidence | all modules, legal, records managers, customers, partners | extraction, classification, summarization, redaction suggestions, document comparison |
| I04 | Analytics, Semantic Metrics and Data Products | define governed metrics, dimensions, operational projections, datasets, dashboards, exports, freshness, and analytical access | Data and Intelligence | Event Bus, Warehouse, Data Governance, Identity, all domain events | analysts, managers, executives, capability teams, partners with scoped access | natural-language query, anomaly detection, forecast assistance, narrative explanation |
| I05 | Executive Command Center | combine strategic metrics, commitments, forecasts, exceptions, decisions, and accountable actions into an executive operating view | Commercial Leadership and Data | Analytics, Forecasting, Marketing Performance, Success, Runtime Operations | executives, business heads, program leaders, board/reporting teams | executive briefs, variance explanation, scenario comparison, decision preparation |

## 2.6 Platform control and trust

| ID | Module | Purpose | Accountable owner | Primary dependencies | Expected users | AI capabilities consumed |
|---|---|---|---|---|---|---|
| P01 | Workflow, Rules and Approval Orchestration | execute durable processes, timers, retries, compensation, human tasks, decisions, escalations, and SLAs | Platform Automation | Identity, Policy, Tasks, Notifications, Events, Audit | all domain modules, operators, approvers, administrators | classification and recommendation steps only; no implicit approval |
| P02 | Notification and Communication Delivery | route transactional notifications, inbox items, digests, email, SMS/WhatsApp, push, voice, and webhooks according to preference and policy | Communication Platform | Consent, Identity, Templates, Integrations, Workflow | all modules, administrators, end users | channel selection suggestions, digest summarization, delivery-failure explanation |
| P03 | Integration and Connector Hub | standardize authorization, mapping, synchronization, webhooks, provider calls, rate limits, reconciliation, and connector health | Integration Platform | Secrets, Events, Workflow, Registry, Observability, Evidence | integration admins, engineers, domain modules, support | mapping suggestions, error summarization, schema assistance, probable-cause diagnostics |
| P04 | Search, Discovery and Retrieval | provide tenant-safe full-text, faceted, semantic, and relationship search across allowed commercial records and knowledge | Search Platform | Identity, Data Governance, domain indexing events, Documents, Knowledge | all users, workspaces, AI gateway | semantic retrieval, query rewriting, result summarization, relevance tuning |
| P05 | Commercial AI Gateway and Assistant Runtime | govern model/provider access, prompts, tools, retrieval, evaluations, cost, safety, and contextual assistant sessions | Commercial AI Platform / Soham | Identity, Policy, Knowledge, Search, Evidence, Agentic Fabric | all workspaces, AI administrators, capability teams | model routing, tool execution, grounded generation, classification, summarization |
| P06 | Administration and Tenant Control Plane | manage tenant setup, licenses, environments, quotas, feature flags, policies, localization, support access, and operational configuration | Platform Engineering | Tenant, Identity, Capability Registry, Secrets, Observability, Governance | tenant admins, platform admins, support, security, release managers | configuration assistance, change-impact summary, drift and anomaly detection |
| P07 | Capability, Extension and Plugin Registry | discover, validate, approve, install, enable, version, health-check, drain, disable, and remove modular capabilities | Platform Architecture | Identity, Governance, Admin, Contracts, Observability, Evidence | platform admins, tenant admins, capability publishers, security | compatibility explanation, dependency analysis, manifest review assistance |
| P08 | Governance, Audit, Evidence and Replay | validate authority and policy, record immutable actions, build evidence and lineage, reconstruct execution, and support independent readiness review | Governance and Reliability | SHAKTI, Evidence Service, Replay Framework, Parikshak, all mutation paths | auditors, security, reviewers, operations, legal, support | evidence summarization, investigation assistance, divergence explanation; no governance decision authority |
| P09 | Observability, Runtime Operations and Reliability | operate health, logs, metrics, traces, SLOs, incidents, capacity, recovery, dependency status, and change correlation | Site Reliability / Alay | OpenTelemetry, deployment platform, all services, Notification, Evidence | SRE, operations, support, engineering, security | incident summaries, probable-cause suggestions, anomaly detection, runbook retrieval |
| P10 | Data Governance, Quality and Lifecycle | own data classification, stewardship, quality rules, lineage, retention, residency, deletion, legal hold, and analytical publication controls | Data Governance and Privacy | Tenant, Identity, Consent, Documents, Analytics, Evidence | data stewards, privacy, legal, analysts, platform teams | quality anomaly detection, classification suggestions, lineage explanation, remediation recommendations |

---

# 3. Architecture Analysis by Module

This section adds the analysis normally expected after suggesting a module:

- **Owns:** canonical data and source-of-truth responsibility.
- **Key decisions:** business decisions the module is authorized to make.
- **Outputs/events:** contracts other modules may depend on.
- **KPIs:** evidence that the module is useful and healthy.
- **Boundary rationale:** why the responsibility should not be hidden inside another module.

## 3.1 Commercial foundation analysis

| ID | Owns | Key decisions | Outputs/events | KPIs | Boundary rationale |
|---|---|---|---|---|---|
| F01 | tenant, legal entity, business unit, region, locale, residency profile | tenant activation, hierarchy, deployment/profile assignment | tenant configured, business unit changed, residency changed | setup time, config errors, hierarchy drift | tenant context affects every record and must not be embedded in CRM |
| F02 | identity links, role assignments, service identities, delegation | authentication posture, granted role/scope, step-up requirement | identity linked, access granted/revoked, delegation expired | login success, access denial quality, stale grants | security authority must remain independent from business modules |
| F03 | account, hierarchy, ownership, lifecycle, customer summary | account status, ownership, merge request, customer classification | account created/changed/merged, owner changed | completeness, duplicate rate, ownership SLA | account truth is reused by sales, marketing, support, partners, and analytics |
| F04 | person, affiliation, role, influence, communication points | contact validation, relationship type, merge recommendation | contact changed, affiliation changed, duplicate review | valid reachability, duplicate rate, relationship coverage | people and relationships change independently of account and lead processes |
| F05 | consent receipt, purpose, preference, suppression, privacy request | channel eligibility, lawful-purpose allowance, retention/deletion action | consent changed, suppression applied, privacy request state | opt-out compliance, request SLA, policy denial accuracy | consent is legal authority and cannot be a campaign flag |
| F06 | product/offer reference, bundle, eligibility, price book reference | product availability, offer compatibility, price source selection | catalog changed, offer retired, price book changed | catalog freshness, configuration errors, stale-price blocks | product and price authority may belong to SETU/Sampada/Artha, not Sales |

## 3.2 Demand and marketing analysis

| ID | Owns | Key decisions | Outputs/events | KPIs | Boundary rationale |
|---|---|---|---|---|---|
| M01 | market definition, persona, strategic objective, portfolio priority | target market, positioning, portfolio investment direction | segment strategy published, objective changed | market coverage, objective attainment, planning cycle time | strategy evolves slower than campaign execution and requires separate stewardship |
| M02 | segment definition, membership rule, audience snapshot | audience eligibility and snapshot timing | audience built/refreshed, member added/removed | audience freshness, reachable rate, overlap, exclusion accuracy | audience logic is reusable across campaigns and channels |
| M03 | marketing plan, budget envelope, allocation, spend commitment | budget allocation, reforecast, spend exception | budget approved, allocation changed, variance raised | utilization, variance, cost per outcome | financial planning should not be hidden inside individual campaigns |
| M04 | campaign, journey, schedule, objective, channel plan | readiness, activation, pause, completion | campaign approved/activated/paused/completed | activation time, conversion, SLA, failure rate | campaign state coordinates many channels and must remain provider-neutral |
| M05 | content asset, template, rights, brand rule, localization version | asset approval, publication eligibility, expiration | asset approved/published/expired, rights changed | reuse, approval time, brand violations, stale assets | content lifecycle and rights outlive a campaign |
| M06 | social publication, community thread reference, moderation state | publish, hide/escalate, response disposition | post scheduled/sent/failed, engagement received | publish success, response time, moderation SLA | social provider behavior and community workflows differ from generic outreach |
| M07 | sequence, step, enrollment, message attempt, reply disposition | enroll, send/skip, stop sequence, route reply | sequence enrolled/completed, message sent, reply classified | reply rate, opt-out rate, SLA, sequence completion | one-to-one and sequenced outreach has state beyond campaign planning |
| M08 | experiment, variant, attribution rule, marketing performance projection | experiment validity, attribution version, winner recommendation | experiment started/completed, attribution refreshed | lift, confidence, attribution coverage, data freshness | measurement must remain independent from campaign self-evaluation |

## 3.3 Revenue and sales analysis

| ID | Owns | Key decisions | Outputs/events | KPIs | Boundary rationale |
|---|---|---|---|---|---|
| R01 | lead, source, qualification, score, assignment, conversion | accept/reject, qualify, route, convert | lead captured/qualified/assigned/converted | speed-to-lead, qualification rate, routing SLA, conversion | a lead is temporary demand state, not a permanent contact record |
| R02 | activity, cadence execution, seller task context, note | next activity, completion, follow-up requirement | activity logged/completed, follow-up created | activity completion, response time, seller adoption | seller execution is high-volume and can evolve separately from opportunity truth |
| R03 | opportunity, stage, value, stakeholders, products, competition, outcome | stage transition, close state, risk posture | opportunity created/stage changed/won/lost | pipeline velocity, stage age, win rate, data quality | pipeline is the central sales aggregate and should not be split across CRM screens |
| R04 | territory, quota, book, capacity rule, ownership assignment | eligible owner, assignment, reassignment, quota allocation | territory changed, quota assigned, ownership changed | coverage, capacity balance, assignment time, exception count | assignment rules affect leads/accounts/opportunities and need independent governance |
| R05 | forecast submission, category, scenario, confidence, snapshot | forecast roll-up, commit posture, scenario comparison | forecast submitted/changed, risk raised | accuracy, bias, coverage, change explainability | forecasting is a time-versioned analytical commitment, not opportunity state |
| R06 | configuration, quote, price calculation, discount, commercial exception | valid bundle, calculated price, exception requirement | quote calculated, discount requested/approved, quote expired | quote time, error rate, discount leakage, approval time | CPQ has financial and product rules that should not live in proposal rendering |
| R07 | proposal/contract version, terms, approval, delivery, signature | document readiness, approval, send, acceptance, expiration | proposal approved/sent/accepted, contract signed | cycle time, revision count, acceptance rate, exception rate | legal document lifecycle and immutable versions need dedicated controls |
| R08 | partner, tier, certification, deal registration, conflict, incentive reference | registration acceptance, conflict resolution, partner eligibility | partner onboarded, deal registered, conflict raised | partner-sourced pipeline, conflict time, active partners | partner authority, visibility, and incentives differ from internal sales |

## 3.4 Customer lifecycle analysis

| ID | Owns | Key decisions | Outputs/events | KPIs | Boundary rationale |
|---|---|---|---|---|---|
| C01 | onboarding plan, milestone, dependency, acceptance, go-live | readiness, milestone acceptance, escalation | onboarding started, milestone completed, go-live accepted | time-to-value, milestone delay, handoff completeness | post-sale delivery is a project lifecycle distinct from sales |
| C02 | success plan, objective, health, adoption, risk, play execution | health posture, intervention, success review state | health changed, risk raised, play started/completed | adoption, health, risk resolution, value realization | success requires longitudinal outcomes beyond support tickets |
| C03 | case, severity, entitlement check, assignment, resolution, escalation | priority, assignment, escalation, closure | case opened/escalated/resolved, incident linked | response/resolution SLA, reopen rate, backlog | support has queue, entitlement, severity, and incident rules |
| C04 | renewal, retention risk, expansion signal, renewal offer and state | renewal strategy, escalation, expansion handoff | renewal opened/at-risk/completed, expansion identified | gross/net retention, renewal cycle, churn, expansion | renewal is a commercial lifecycle with deadlines and contract dependencies |
| C05 | feedback item, survey, theme, sentiment, journey issue, closed-loop action | theme validation, escalation, feedback closure | feedback received, theme detected, action closed | response rate, theme recurrence, closure time, sentiment trend | customer feedback must remain analyzable beyond individual cases |
| C06 | meeting, participant, provider reference, recording consent, transcript, action item | scheduling, recording eligibility, summary approval | meeting scheduled/completed, action item created | scheduling time, no-show rate, action completion | meetings connect all domains but need provider and consent-specific state |

## 3.5 Intelligence and productivity analysis

| ID | Owns | Key decisions | Outputs/events | KPIs | Boundary rationale |
|---|---|---|---|---|---|
| I01 | task, queue, SLA, assignment, dependency, completion receipt | assignment, priority, escalation, completion | task created/assigned/completed/overdue | SLA attainment, backlog age, workload balance | task execution is reusable across every business workflow |
| I02 | knowledge item, collection, taxonomy, owner, review state, access scope | publish, retire, resolve conflict, review date | knowledge published/retired/stale | answer success, freshness, reuse, gap count | knowledge authority and review differ from raw document storage |
| I03 | document, version, classification, retention, legal hold | publish/share, retention action, legal hold, disposal | document versioned/classified/published/disposed | retrieval, retention compliance, storage growth, scan failure | records require immutable version and retention controls |
| I04 | metric definition, semantic dimension, projection, dataset, dashboard, export | metric version, dataset publication, freshness posture | metric changed, projection refreshed, anomaly detected | freshness, adoption, reconciliation, query latency | governed analytics cannot be rebuilt independently in every workspace |
| I05 | executive view, decision item, commitment, exception, action owner | escalation, commitment, cross-domain intervention | executive decision recorded, commitment changed | decision closure, forecast variance, unresolved critical exceptions | executives need cross-domain projections without creating a new source of truth |

## 3.6 Platform control and trust analysis

| ID | Owns | Key decisions | Outputs/events | KPIs | Boundary rationale |
|---|---|---|---|---|---|
| P01 | workflow definition/version, instance, timer, task, compensation, approval state | next step, retry, timeout, compensation, approval routing | workflow started/completed/failed, approval requested/decided | completion, wait time, retry rate, stuck workflows | long-running state must survive process restarts and cross domain boundaries |
| P02 | notification request, template reference, delivery attempt, receipt, digest | channel routing, send eligibility, retry/suppress | notification queued/sent/failed/read | delivery, latency, bounce, suppression accuracy | delivery providers and preference enforcement should not be repeated in modules |
| P03 | connector account, mapping, cursor, webhook receipt, sync job, health | authorize/suspend, mapping version, retry/reconcile | connector active/degraded/revoked, sync completed | freshness, error rate, backlog, auth failures | provider-specific complexity is isolated behind domain-neutral ports |
| P04 | search index document, index version, query policy, relevance config | index eligibility, tenant filter, ranking configuration | record indexed/removed, index rebuilt | latency, relevance, zero-result rate, freshness | search copies data and must not become a hidden source of truth |
| P05 | prompt/tool/model policy, assistant session, recommendation, evaluation record | provider/model eligibility, tool allowance, context scope | recommendation created/applied/rejected, evaluation completed | groundedness, apply rejection, cost, latency, safety blocks | AI is replaceable and must remain outside transactional authority |
| P06 | tenant configuration, feature grant, quota, environment binding, support session | enablement, quota, support access, rollout | config changed, feature enabled, quota exceeded | change failure, drift, support access, setup time | operational configuration must be governed separately from domain records |
| P07 | capability manifest, publisher, compatibility, grant, installed version, lifecycle | discover/approve/enable/drain/disable | capability validated/enabled/degraded/disabled | install success, incompatible packages, degraded time | extensions need explicit scope and lifecycle instead of hidden code paths |
| P08 | policy/evidence reference, audit event, lineage, replay record, readiness result | governance posture, evidence acceptance, replay equivalence, readiness | action audited, evidence registered, replay diverged, readiness changed | evidence completeness, replay success, policy denials, audit lag | trust authorities must remain independent from orchestration and business outcomes |
| P09 | service/dependency status, SLO, incident, runbook link, recovery evidence | page/ticket, degrade/disable, recovery declaration | incident opened/resolved, SLO burn, dependency changed | availability, latency, MTTR, error budget, restore success | operational truth spans every module but owns no business decision |
| P10 | classification, steward, quality rule, retention schedule, deletion/hold state, lineage policy | publish data product, retain/delete, quality acceptance, residency placement | quality failed, retention due, deletion completed, lineage changed | quality score, unresolved issues, retention compliance, deletion SLA | data obligations cross modules and require independent legal/steward authority |

---

# 4. Portfolio Analysis

## 4.1 Core, optional, and deployment-specific modules

| Classification | Modules |
|---|---|
| Mandatory platform core | F01-F05, I01-I04, P01-P10 |
| Mandatory commercial core | R01-R03, R06-R07, M04, C01-C04 |
| Common but tenant-configurable | F06, M01-M03, M05-M08, R04-R05, R08, C05-C06, I05 |
| Connector/provider dependent | M06-M07, C06, P02-P03 |
| May be external authority | F02 Identity, F06 Catalog/Pricing, R06 CPQ, P08 Governance/Evidence, P09 Observability |
| Restricted in government/air-gap | external social connectors, public AI models, cloud-only communication providers |

## 4.2 Suggested delivery waves

| Wave | Outcome | Modules |
|---|---|---|
| Foundation | secure tenant-aware platform with contracts, workflows, evidence, and operations | F01-F05, I01, I03, P01-P10 |
| Revenue core | customer-to-contract vertical slice | F06, R01-R03, R06-R07, C06 |
| Demand engine | audience-to-lead and governed outreach | M02, M04-M07, M08 |
| Customer lifecycle | onboarding through renewal and support | C01-C05 |
| Scale and strategy | territory, forecasting, partners, planning, executive operation | M01, M03, R04-R05, R08, I02, I04-I05 |

## 4.3 Modules that should not be collapsed

| Tempting collapse | Why it is unsafe |
|---|---|
| Contact into Lead | a contact is a durable person; a lead is temporary demand state |
| Consent into CRM | consent is legal authority with independent evidence and retention |
| CPQ into Proposal | calculation and financial rules differ from document lifecycle |
| Campaign into Outreach | campaign planning differs from per-recipient sequence state |
| Knowledge into Documents | knowledge has publication, taxonomy, conflict, and review semantics |
| Analytics into Executive Command Center | analytics owns metrics; the command center owns no underlying truth |
| Workflow into each domain | durable waiting, retry, compensation, and approvals are shared platform concerns |
| Audit into application logs | audit/evidence must be immutable, complete, and independently reviewable |
| AI into every module | model access, retrieval, evaluation, safety, and evidence require one governed gateway |
| Observability into Administration | operations monitors runtime truth; administration changes configuration |

## 4.4 AI authority classes

| Class | Allowed examples | Prohibited without normal command/approval |
|---|---|---|
| Retrieval | search, cite, summarize authorized records | retrieving records outside user scope |
| Classification | sentiment, intent, case type, response type | final legal/privacy/governance determination |
| Recommendation | next action, segment, risk, owner suggestion | autonomous assignment, pricing, publication, release |
| Drafting | email, proposal text, campaign copy, meeting summary | direct send/publish/sign |
| Prediction | forecast, churn risk, propensity, anomaly | silent mutation of business state |
| Tool execution | read APIs and explicitly allowed reversible tools | unrestricted database, secrets, policy, plugin, export, or approval access |

## 4.5 Cross-module context carried everywhere

Every command, event, task, connector action, AI request, and evidence record carries:

- tenant and business-unit context;
- actor or workload identity;
- trace, correlation, and causation identifiers;
- contract and schema version;
- data classification and purpose where required;
- idempotency key for externally initiated mutations;
- policy and approval references for governed actions.

## 4.6 Review questions for each module

Before implementation, confirm:

1. What exact aggregate or record is the source of truth?
2. Which decisions may this module make without another authority?
3. Which actions require human, finance, legal, privacy, brand, or governance approval?
4. Which APIs and events are stable public contracts?
5. What tenant, region, classification, retention, and residency rules apply?
6. What is the failure mode when a dependency is unavailable?
7. What evidence is required to explain and replay a high-impact action?
8. Which KPI measures business value, and which SLO measures runtime health?
9. Can the module be disabled or replaced without corrupting historical records?
10. Is the module logically separate only, or does it justify independent deployment?

---

# 5. AI Consumption Rules

All AI consumption goes through the Commercial AI Gateway owned by Soham's Commercial AI
Runtime.

The gateway:

- selects a permitted provider and model;
- applies tenant, purpose, and data-classification policy;
- retrieves only authorized context;
- records prompt/template, model, tools, policy, trace, input references, and output hash;
- evaluates groundedness, safety, latency, and cost;
- returns a recommendation, draft, classification, prediction, or summary;
- never bypasses domain validation, authorization, consent, workflow, or approval.

The owning domain module converts an accepted AI suggestion into a normal versioned
command. The command is then re-authorized, validated, audited, and approved like any
human-created command.

# 6. Cross-Team Accountability

| Concern | Accountable | Consulted |
|---|---|---|
| Domain contracts and aggregates | domain capability owner | platform, data, security |
| Tenant and identity model | Platform Engineering | SETU, security, enterprise architecture |
| Consent and privacy | Privacy and Trust | legal, marketing, customer teams, data governance |
| Policy and approval taxonomy | Governance and Security | domain owners, finance, legal, operations |
| AI provider and prompt runtime | Soham - Commercial AI Runtime | security, domain owners, knowledge |
| Infrastructure and delivery | Alay - Infrastructure and DevOps | platform engineering, security |
| Design system and workspace primitives | Chandragupta - Design System | all workspace owners |
| Customer experience signals | Dhriti - Customer Experience Intelligence | CRM, success, support, analytics |
| Commercial knowledge | Hritik - Commercial Knowledge Intelligence | documents, marketing, sales |
| Marketing intelligence | Yaseen - Marketing Intelligence | campaign, analytics, CRM |
| Outreach intelligence | Soham Morankar - Outreach Intelligence | outreach, consent, CRM |
| Data definitions and quality | Data Governance and Intelligence | all module owners |
