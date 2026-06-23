# Phase 4 - Dashboard and Workspace Architecture

## 1. Design objective

The platform uses operator workspaces instead of traditional application pages. A page
usually presents one record type and leaves the user to assemble context manually. A
workspace presents the decisions, signals, queues, records, evidence, and permitted
commands needed to complete a business outcome.

A workspace does not own domain data. CRM, Campaign Management, Analytics, Knowledge,
and other attachable capabilities remain the systems of record. The workspace is a
role-aware composition over those capabilities.

The design has five goals:

1. Place exceptions and decisions before navigation and record browsing.
2. Keep the current business context visible while the operator works.
3. Expose only commands authorized for the actor, tenant, record, and operating state.
4. Make AI assistance grounded, reviewable, and unable to bypass policy.
5. Allow capabilities, panels, queues, and commands to be attached through versioned
   contracts rather than hard-coded workspace coupling.

## 2. Workspace composition contract

Every workspace implements the same composition contract.

| Contract area | Required behavior |
|---|---|
| Identity | Declare workspace ID, version, owner, supported roles, and tenant profiles |
| Objective | State the outcome the workspace helps an operator achieve |
| Context | Carry tenant, role, organizational scope, time period, selected record, locale, and data classification |
| Signals | Present KPIs, trends, risk, confidence, freshness, and threshold status |
| Work queues | Present prioritized tasks, approvals, exceptions, replies, failures, and service-level deadlines |
| Panels | Compose capability-owned read models without copying transactional ownership |
| Commands | Declare command name, required permission, validation, approval policy, idempotency behavior, and audit class |
| AI assistance | Declare allowed tools, grounding sources, output type, confidence, citations, and human-review requirement |
| Evidence | Link source records, policy decisions, approvals, event history, and audit receipts |
| Collaboration | Support assignments, notes, mentions, handoffs, and decision records |
| Notification | Subscribe to relevant events and route alerts according to severity and user preference |
| Extension | Register panels, cards, queue providers, commands, filters, and AI tools through signed capability metadata |
| Resilience | Define empty, loading, stale, partial, degraded, unauthorized, and failed states |
| Accessibility | Support keyboard operation, focus order, text alternatives, scalable text, and non-color status indicators |

### 2.1 Standard workspace frame

```text
+----------------------------------------------------------------------------------+
| Tenant | Workspace | Scope | Period | Search | Alerts | Help | Actor              |
+--------------------+--------------------------------------+----------------------+
| Scope and views    | Decision canvas                      | Context inspector    |
| saved views        | signals and exceptions               | selected record      |
| teams/segments     | work queue and main projection       | evidence and history |
| filters            | approvals and collaboration          | AI assistant         |
+--------------------+--------------------------------------+----------------------+
| Allowed commands | approval state | freshness | confidence | audit receipt       |
+----------------------------------------------------------------------------------+
```

The frame is persistent. Selecting an item updates the center canvas and context
inspector without discarding scope, filters, or queue position.

### 2.2 Workspace communication

```text
Workspace shell
  -> requests composition manifest for tenant, role, and enabled capabilities
  -> requests read projections through the workspace BFF and API gateway
  -> subscribes to authorized event projections for live queue and signal updates
  -> sends commands through API authorization and workflow policy checks
  -> receives command result, workflow state, and audit receipt
  -> invokes AI only with permission-filtered context and approved tools
```

Communication rules:

- The frontend never reads a capability database directly.
- The workspace BFF aggregates read models but does not become a system of record.
- Commands are re-authorized at execution time; hiding a button is not authorization.
- Long-running actions return an operation or workflow ID rather than holding the
  request open.
- Events refresh projections. Events do not silently perform high-impact UI commands.
- AI output is a recommendation, summary, classification, or draft until an authorized
  human or deterministic policy submits a command.
- Every panel displays its data source and freshness when that information affects a
  decision.

### 2.3 Standard state model

| State | Workspace behavior |
|---|---|
| Loading | Preserve frame and filters; show which projections are pending |
| Empty | Explain why no items exist and offer a permitted next action |
| Stale | Show last successful refresh and prevent freshness-sensitive commands where required |
| Partial | Render available panels and identify unavailable capability projections |
| Degraded | Disable affected actions, preserve drafts, and provide recovery guidance |
| Unauthorized | Hide sensitive values, explain access boundary, and provide an access-request path where allowed |
| Conflict | Preserve the operator's draft and present current versus attempted values |
| Failed | Give a correlation ID, safe retry option, and support or incident route |

### 2.4 Common panel types

| Panel type | Function |
|---|---|
| Signal card | Current value, target, trend, freshness, confidence, and drill-down |
| Decision queue | Ranked exceptions requiring an operator choice |
| Work queue | Tasks ordered by urgency, impact, dependency, and SLA |
| Record projection | Capability-owned records shaped for the current role and decision |
| Timeline | Activities, events, approvals, state changes, and evidence |
| Context inspector | Selected record, relationships, permissions, provenance, and history |
| AI assistant | Grounded analysis and drafts with citations and explicit action boundaries |
| Approval panel | Policy result, approvers, separation-of-duty checks, and decision history |
| Collaboration panel | Owner, watchers, notes, mentions, handoff, and decision log |
| Health panel | Data freshness, connector health, projection lag, and degraded dependencies |

## 3. Workspace catalog

| Workspace | Primary outcome | Primary operating horizon |
|---|---|---|
| Executive Command Center | Direct commercial performance and cross-functional intervention | week, month, quarter |
| Sales Workspace | Progress qualified demand into governed revenue outcomes | today, week, quarter |
| CRM Workspace | Maintain trusted customer and relationship data | immediate, weekly stewardship |
| Campaign Workspace | Plan, approve, execute, and optimize campaigns | launch cycle |
| Outreach Workspace | Conduct compliant, contextual conversations at scale | now, today, sequence cycle |
| Marketing Workspace | Direct portfolio, funnel, content, and growth investment | week, month, quarter |
| Knowledge Workspace | Create and govern trusted reusable knowledge | continuous, review cycle |
| Partner Workspace | Operate partner relationships, co-selling, and enablement | week, quarter |
| University Workspace | Manage institution engagement, programs, events, and partnerships | intake and academic cycle |
| Government Workspace | Operate governed programs and cases with complete evidence | case and program cycle |
| Operations Workspace | Maintain platform health, recover failures, and control change | real time, shift, release |

## 4. Detailed workspace designs

## 4.1 Executive Command Center

**Purpose:** Give executives one governed view of commercial trajectory, material risks,
cross-functional dependencies, and decisions requiring intervention. It is not a generic
BI dashboard; every exception must lead to an accountable decision or delegated action.

**Who uses it?** CEO, CRO, CMO, COO, business-unit heads, regional leaders, finance
partners, and authorized program leaders.

**What decisions happen there?** Commit or revise forecast; redirect investment; resolve ownership
conflicts; escalate customer, campaign, delivery, or compliance risk; approve major
exceptions; assign an intervention owner.

**Capabilities and dependencies:** Analytics, Opportunity Management, Campaign
Management, CRM, Customer Success, Finance/ERP integration, Workflow Engine, Audit Logs,
and Observability.

**Signals and KPIs:** Pipeline coverage; forecast versus plan; win rate; sales velocity;
campaign contribution; customer health; renewal exposure; cost of acquisition; regional
variance; data freshness; confidence range; unresolved critical decisions.

**Work queues:** Material forecast gaps; high-value opportunities at risk; strategic
customer escalation; campaign overrun; approval bottleneck; integration or data-quality
issue affecting executive reporting.

**Panels:** Enterprise scorecard; trajectory and forecast; exception register; regional
and segment comparison; customer-risk portfolio; campaign and pipeline contribution;
decision log; AI executive brief.

**Commands:** Assign intervention; request recovery plan; approve or reject exception;
change executive commitment; open scenario; acknowledge risk; schedule review; export
board pack subject to classification policy.

**What AI capabilities assist there?** Produce cited executive briefs; explain variance; cluster related
risks; compare scenarios; identify contradictory forecasts; draft questions for owners.
AI cannot change commitments, allocate budget, approve exceptions, or suppress risks.

**Permissions and approvals:** Row and metric visibility follows organizational scope.
Compensation, regulated, personally identifiable, and government-classified details are
masked unless explicitly granted. Commitment changes and material exceptions require
named authority and a decision record.

**Degraded states:** If a source is stale, the affected KPI is marked stale and excluded
from automated narrative claims. If finance or pipeline projections disagree, both
values and reconciliation ownership are shown. Export is disabled if classification or
freshness checks fail.

**Extension points:** Executive KPI provider; exception provider; scenario model;
industry benchmark; board-pack renderer; decision workflow; domain-specific risk card.

```text
+----------------------------------------------------------------------------------+
| EXECUTIVE COMMAND CENTER | Quarter | Enterprise | Freshness and confidence        |
+----------------------+--------------------------------------+--------------------+
| Strategic signals    | Exceptions requiring decision        | Executive brief    |
| forecast / growth    | impact / owner / deadline / evidence | citations          |
| retention / risk     | cross-functional intervention queue  | scenarios          |
+----------------------+--------------------------------------+--------------------+
| Trajectory and portfolio comparison | Decision log | Allowed executive commands  |
+----------------------------------------------------------------------------------+
```

## 4.2 Sales Workspace

**Purpose:** Organize each seller's book of business around the next best governed action,
not around separate lead, contact, opportunity, meeting, and proposal pages.

**Who uses it?** SDRs, business-development representatives, account executives,
account managers, sales managers, solution consultants, and revenue operations.

**What decisions happen there?** Which account or lead to pursue; how to prepare for a meeting; whether an
opportunity can advance; when to involve specialists; whether a proposal or discount
needs approval; what forecast category is defensible.

**Capabilities and dependencies:** Lead Management, Contact Management, Opportunity
Management, CRM, Calendar and Meetings, Proposal Management, Outreach, Documents,
Analytics, Workflow Engine, and consent policy.

**Signals and KPIs:** Due follow-ups; pipeline coverage; stage age; engagement recency;
meeting outcomes; next-step completeness; opportunity risk; proposal status; win
probability; forecast movement; quota progress.

**Work queues:** Today's follow-ups; inbound leads; opportunities without next steps;
meeting preparation; proposal approvals; stale deals; consent exceptions; manager review.

**Panels:** My day; account and relationship brief; priority pipeline; opportunity room;
meeting timeline; proposal and document status; forecast view; manager coaching panel.

**Commands:** Qualify lead; assign owner; log activity; schedule meeting; create task;
advance stage; request specialist; generate proposal draft; submit discount approval;
update forecast; close outcome with reason.

**What AI capabilities assist there?** Prepare meeting briefs; rank follow-ups; summarize account history;
identify missing stakeholders; explain opportunity risk; draft follow-up and proposal
content; suggest forecast evidence. AI cannot send outreach, alter stage, change price,
or commit forecast without authorized submission.

**Permissions and approvals:** Sellers see assigned books and shared teams. Managers gain
team aggregation and coaching access. Discount, non-standard terms, reassignment, and
bulk export use policy-driven approvals.

**Degraded states:** Calendar failure preserves task creation and manual meeting entry.
Outreach failure preserves drafts and queues delivery. Stale analytics removes ranking
confidence but retains transactional records. Proposal failure prevents stage completion
when proposal evidence is mandatory.

**Extension points:** Qualification model; sales methodology; forecast model; coaching
card; pricing/CPQ adapter; meeting provider; industry account brief; playbook action.

```text
+----------------------------------------------------------------------------------+
| SALES WORKSPACE | My book | Team | Quarter | Search                              |
+----------------------+--------------------------------------+--------------------+
| My day and queues    | Priority pipeline / opportunity room | Account context    |
| follow-ups/approvals | stage / value / risk / next action   | people / evidence  |
+----------------------+--------------------------------------+--------------------+
| Meeting and proposal timeline | AI sales assistant | Allowed sales commands      |
+----------------------------------------------------------------------------------+
```

## 4.3 CRM Workspace

**Purpose:** Maintain a trusted, governed customer graph across organizations, people,
relationships, consent, ownership, and source systems.

**Who uses it?** CRM administrators, revenue operations, customer success, support,
sales operations, data stewards, privacy teams, and authorized frontline users.

**What decisions happen there?** Create or correct a record; choose the authoritative source; merge
duplicates; resolve ownership; connect relationships; repair consent; quarantine suspect
data; approve export or deletion.

**Capabilities and dependencies:** CRM, Contact Management, Lead Management, Customer
Success, Integration Layer, identity resolution, consent service, data quality, Audit
Logs, and records policy.

**Signals and KPIs:** Completeness; duplicate rate; invalid contact rate; consent
coverage; source conflict count; ownerless records; stale accounts; merge backlog;
integration freshness; stewardship SLA.

**Work queues:** Suspected duplicates; source conflicts; missing owner; consent
exceptions; failed enrichment; deletion or access requests; quarantine review; bulk
import validation.

**Panels:** Customer graph; account and contact projection; relationship map; source and
lineage inspector; data-quality scorecard; consent history; merge comparison; activity
timeline.

**Commands:** Create or correct record; assign owner; link relationship; request merge;
approve merge; select authoritative value; quarantine; restore; request enrichment;
export or delete through policy workflow.

**What AI capabilities assist there?** Suggest entity matches; summarize account history; detect anomalous or
missing values; recommend taxonomy and relationships; explain why records may be
duplicates. AI cannot merge, delete, overwrite source authority, or infer consent.

**Permissions and approvals:** Field-level protection applies to personal and sensitive
data. Merge, delete, bulk update, export, and source-authority changes require elevated
stewardship permissions and may require privacy approval.

**Degraded states:** Source failures retain last known values with provenance and
freshness. Identity resolution failure routes candidates to manual review. Consent
uncertainty blocks outreach-dependent commands. Partial records remain visible but are
clearly marked.

**Extension points:** Identity matcher; enrichment provider; validation rule; data
quality card; source adapter; relationship type; consent regime; stewardship workflow.

```text
+----------------------------------------------------------------------------------+
| CRM WORKSPACE | Data quality | Duplicate queue | Source freshness                |
+----------------------+--------------------------------------+--------------------+
| Stewardship queues   | Customer graph and record projection | Source inspector   |
| duplicates / consent | account / contact / relationships    | lineage / history  |
+----------------------+--------------------------------------+--------------------+
| Merge comparison | Privacy evidence | AI match suggestions | Steward commands    |
+----------------------------------------------------------------------------------+
```

## 4.4 Campaign Workspace

**Purpose:** Move campaigns from objective and audience definition through review,
activation, measurement, optimization, and closure using one governed operating surface.

**Who uses it?** Campaign managers, regional marketers, growth teams, content teams,
channel specialists, brand reviewers, legal reviewers, and marketing operations.

**What decisions happen there?** Define audience and exclusions; choose channel mix; approve content and
budget; schedule launch; pause or continue; change allocation; end an experiment; record
campaign learning.

**Capabilities and dependencies:** Campaign Management, Marketing, Segmentation,
Outreach, Social Publishing, Documents, Analytics, Workflow Engine, consent service,
channel connectors, and budget/finance integration.

**Signals and KPIs:** Readiness score; reachable audience; consent exclusions; asset and
approval completeness; spend; delivery; engagement; conversion; attributed pipeline;
experiment confidence; anomalies; frequency and fatigue.

**Work queues:** Campaign drafts; missing assets; policy failures; approvals; launch
readiness; rejected channel items; overspend or underdelivery; experiment decisions;
post-campaign review.

**Panels:** Campaign portfolio; plan and brief; audience builder; content and channel
matrix; readiness checklist; approval chain; schedule; live performance; experiment
results; retrospective.

**Commands:** Create campaign; select audience; add exclusion; attach asset; validate;
submit approval; schedule; activate; pause; resume; reallocate within policy; close and
publish learning.

**What AI capabilities assist there?** Critique campaign plan; suggest audience or channel options; detect
content gaps; predict risk; explain anomalies; summarize experiment results; draft
retrospective. AI cannot activate, change budget, override consent, or publish content.

**Permissions and approvals:** Brand, legal, privacy, budget, and jurisdiction policies
create independent gates. Activation requires all mandatory approvals and a fresh
readiness check. Emergency pause may be granted more broadly than resume.

**Degraded states:** A failed channel is isolated and shown separately. Unknown delivery
outcomes enter reconciliation before retry. Stale consent blocks activation for affected
audiences. Analytics failure permits safe pause but not unsupported optimization.

**Extension points:** Audience provider; channel adapter; readiness rule; approval stage;
attribution model; experiment method; creative validator; budget policy; campaign panel.

```text
+----------------------------------------------------------------------------------+
| CAMPAIGN WORKSPACE | Draft > Review > Approved > Scheduled > Active > Closed     |
+----------------------+--------------------------------------+--------------------+
| Portfolio and queue  | Plan / audience / assets / schedule  | Readiness/approval |
| drafts / risk / SLA  | performance and experiments          | policy / evidence  |
+----------------------+--------------------------------------+--------------------+
| AI campaign critic | Channel health | Allowed lifecycle commands                 |
+----------------------------------------------------------------------------------+
```

## 4.5 Outreach Workspace

**Purpose:** Help operators conduct timely, personalized, and compliant conversations
across supported channels while preserving one conversation history.

**Who uses it?** SDRs, account executives, customer-success teams, partner teams,
recruiters, admissions or university outreach teams, and approved program operators.

**What decisions happen there?** Who is eligible to contact; which channel and sequence step to use; how to
respond; when to pause or stop; when a reply becomes a lead, task, escalation, or case.

**Capabilities and dependencies:** Outreach, Contact Management, CRM, Campaign
Management, Email, Calendar, WhatsApp, approved social connectors, consent and preference
service, templates, Workflow Engine, and Audit Logs.

**Signals and KPIs:** Due steps; deliverability; reply rate; positive-response rate;
opt-outs; blocked contacts; sequence conversion; overdue replies; channel health; local
time eligibility; SLA.

**Work queues:** Due now; replied; approval required; bounced; blocked by consent;
waiting; handoff; escalated; failed or unknown delivery; manual review.

**Panels:** Sequence queue; unified conversation; contact and account context; channel
eligibility; composer; template and playbook; reply classification; delivery evidence.

**Commands:** Enroll or remove from sequence; draft message; request review; send;
schedule; skip; stop sequence; record opt-out; classify reply; create lead, task,
meeting, opportunity, or escalation.

**What AI capabilities assist there?** Draft contextual messages; summarize conversation; classify reply;
recommend next step and channel; translate within approved language policy; detect
sensitive or risky wording. AI cannot infer consent, send messages, conceal generated
content, or continue after an opt-out.

**Permissions and approvals:** Channel, geography, recipient class, purpose, quiet hours,
frequency, consent, and template rules are checked at send time. Sensitive programs may
require message review or approved templates only.

**Degraded states:** Drafting continues when a provider is unavailable, but sending is
queued or disabled. Unknown provider outcomes are reconciled before retry to prevent
duplicates. Consent service unavailability blocks send. Conversation history identifies
missing channel segments.

**Extension points:** Channel adapter; reply classifier; template library; send policy;
translation provider; sequence strategy; compliance checker; handoff action.

```text
+----------------------------------------------------------------------------------+
| OUTREACH WORKSPACE | Due now | Replies | Blocked | Channel health                |
+----------------------+--------------------------------------+--------------------+
| Sequence queues      | Conversation and governed composer    | Contact context    |
| due / waiting / error| timeline / draft / delivery state     | consent / account  |
+----------------------+--------------------------------------+--------------------+
| AI draft and classification | Evidence | Review / send / stop commands           |
+----------------------------------------------------------------------------------+
```

## 4.6 Marketing Workspace

**Purpose:** Direct the broader marketing portfolio across demand, brand, content,
channels, audiences, experiments, and contribution to commercial outcomes.

**Who uses it?** CMO, marketing directors, growth leaders, product marketing, content
leaders, brand teams, analysts, and marketing operations.

**What decisions happen there?** Allocate portfolio attention and budget; identify funnel gaps; prioritize
content; select experiments; compare regions and audiences; interpret attribution;
escalate campaign or channel underperformance.

**Capabilities and dependencies:** Marketing, Campaign Management, Analytics, Knowledge,
Documents, Social Publishing, CRM, Opportunity Management, web/product analytics,
finance, and experimentation services.

**Signals and KPIs:** Demand creation; funnel conversion; sourced and influenced
pipeline; reach; engagement; content reuse; brand signals; acquisition cost; return on
spend; experiment confidence; channel mix; audience saturation.

**Work queues:** Portfolio decisions; content gaps; campaigns at risk; unreviewed
experiments; attribution anomalies; budget variance; brand or compliance escalations;
quarterly planning actions.

**Panels:** Marketing scorecard; funnel and journey; portfolio map; audience insight;
content performance; channel contribution; experiment board; planning assumptions;
campaign drill-down.

**Commands:** Create planning initiative; assign content brief; propose budget change;
open campaign; start experiment approval; acknowledge anomaly; request analysis; publish
portfolio decision; create cross-functional action.

**What AI capabilities assist there?** Explain trends; discover content gaps; cluster audience behavior;
generate experiment hypotheses; compare attribution views; draft planning narrative.
AI cannot approve spend, declare causal impact without evidence, or publish claims.

**Permissions and approvals:** Aggregated performance is broadly available by role, while
customer-level detail, budget, and competitive intelligence are separately scoped.
Budget and external claim changes require finance, brand, legal, or executive approval
according to policy.

**Degraded states:** Attribution disagreement displays model-specific results rather than
a false single answer. Missing channels reduce confidence and disclose coverage.
Analytics lag prevents time-sensitive optimization but not planning notes.

**Extension points:** Attribution model; funnel definition; experiment provider; content
performance panel; brand-listening source; benchmark source; planning workflow.

```text
+----------------------------------------------------------------------------------+
| MARKETING WORKSPACE | Portfolio | Funnel | Audience | Period                     |
+----------------------+--------------------------------------+--------------------+
| Portfolio decisions  | Funnel / content / channel analysis   | Assumptions        |
| risks / gaps / plans | experiments and campaign contribution | evidence / AI      |
+----------------------+--------------------------------------+--------------------+
| Budget and action proposals | Decision log | Approved marketing commands         |
+----------------------------------------------------------------------------------+
```

## 4.7 Knowledge Workspace

**Purpose:** Create, review, publish, retrieve, and retire trusted knowledge with clear
ownership, classification, provenance, and reuse.

**Who uses it?** Knowledge curators, subject-matter experts, product marketing,
enablement, policy owners, legal reviewers, support authors, and all authorized readers.

**What decisions happen there?** Create or revise knowledge; resolve conflicts; approve publication;
classify access; set review date; select authoritative source; retire or place on legal
hold; approve content for AI retrieval.

**Capabilities and dependencies:** Knowledge, Document Management, search/indexing,
taxonomy, identity and authorization, Workflow Engine, Audit Logs, source repositories,
and AI retrieval services.

**Signals and KPIs:** Search success; unanswered queries; stale content; conflicts;
review SLA; reuse; citation coverage; ownerless items; restricted-content access
attempts; AI retrieval quality.

**Work queues:** Draft review; stale item; conflict resolution; access request; missing
owner; broken citation; ingestion failure; legal hold; AI-index approval.

**Panels:** Collections and taxonomy; search; article editor; source and version
comparison; governance inspector; conflict resolver; usage analytics; AI retrieval test.

**Commands:** Create draft; link source; classify; assign owner; request review; approve;
publish; supersede; retire; legal hold; grant access; include or exclude from AI index.

**What AI capabilities assist there?** Summarize; suggest taxonomy; identify duplicates and contradictions;
extract candidate facts; answer with citations; identify knowledge gaps. AI cannot
publish, change classification, select legal authority, or answer without permitted
grounding.

**Permissions and approvals:** Read, edit, approve, publish, classify, and legal-hold
permissions are separate. A publisher cannot approve their own high-risk policy content
where separation of duty is required.

**Degraded states:** Search failure preserves direct navigation and editing. Index lag
shows publication versus retrieval status. Source loss preserves the version with a
broken-provenance warning. AI retrieval is disabled when permission filtering is
uncertain.

**Extension points:** Repository connector; parser; taxonomy provider; review workflow;
content type; citation validator; retrieval strategy; quality evaluator; editor panel.

```text
+----------------------------------------------------------------------------------+
| KNOWLEDGE WORKSPACE | Published | Stale | Conflicts | Review SLA                 |
+----------------------+--------------------------------------+--------------------+
| Collections/queues   | Search, content editor, versions      | Governance         |
| review / stale / hold| sources / citations / usage           | owner / access     |
+----------------------+--------------------------------------+--------------------+
| AI retrieval test | Conflict resolution | Publish and lifecycle commands         |
+----------------------------------------------------------------------------------+
```

## 4.8 Partner Workspace

**Purpose:** Provide internal channel teams and external partners a shared but
policy-separated environment for relationship management, deal registration, co-selling,
enablement, claims, and performance.

**Who uses it?** Partner managers, alliance leaders, channel operations, partner
sellers, partner administrators, finance reviewers, and compliance teams.

**What decisions happen there?** Accept deal registration; resolve ownership conflict; select co-sell
action; grant enablement; approve market-development activity or claim; assess partner
health; renew or suspend partner status.

**Capabilities and dependencies:** Partner Management, CRM, Opportunity Management,
Proposal Management, Campaign Management, Knowledge, Documents, Workflow Engine,
identity federation, finance/ERP, and Audit Logs.

**Signals and KPIs:** Registered pipeline; sourced and influenced revenue; acceptance
rate; overlap conflicts; certification status; enablement completion; activity funds;
claim status; partner health; SLA and compliance exceptions.

**Work queues:** Deal registrations; overlap disputes; co-sell actions; expiring
certifications; content access requests; campaign approvals; fund and claim reviews;
partner onboarding tasks.

**Panels:** Partner profile; joint pipeline; deal registration; co-sell room; enablement
and certification; campaign and fund activity; claim evidence; performance scorecard.

**Commands:** Register deal; accept, reject, or request evidence; assign co-sell owner;
share approved material; request enablement; submit campaign; submit claim; approve
within authority; suspend access; initiate renewal.

**What AI capabilities assist there?** Summarize partner activity; match partner strengths to opportunities;
recommend enablement; identify missing claim evidence; draft joint-account brief. AI
cannot accept registrations, resolve conflicts, approve funds, or expose one partner's
confidential data to another.

**Permissions and approvals:** External partner users receive organization-bound views.
Internal-only notes, margin, conflict evidence, and other partners' data are excluded.
Funds, claims, and status changes require policy-based approvals.

**Degraded states:** Identity federation failure blocks external access without affecting
internal review. Finance failure queues claims without marking them paid. CRM conflict
shows provisional ownership and blocks duplicate acceptance.

**Extension points:** Partner tier model; deal-registration policy; certification
provider; marketplace connector; fund workflow; claim validator; co-sell panel.

```text
+----------------------------------------------------------------------------------+
| PARTNER WORKSPACE | Partner | Region | Tier | Shared/Internal view               |
+----------------------+--------------------------------------+--------------------+
| Registration queues  | Joint pipeline and co-sell actions    | Partner context    |
| claims / enablement  | campaigns / funds / certifications    | access / evidence  |
+----------------------+--------------------------------------+--------------------+
| AI partner brief | Collaboration | Governed partner commands                    |
+----------------------------------------------------------------------------------+
```

## 4.9 University Workspace

**Purpose:** Manage institution relationships, program interest, admissions or
recruitment outreach, events, placements, research or commercial partnerships, and
long-cycle engagement in one institution-centered workspace.

**Who uses it?** University-relations teams, admissions or outreach teams, placement
teams, partnership managers, program leaders, event coordinators, and authorized
institution representatives.

**What decisions happen there?** Prioritize institutions; map stakeholders; match programs or
opportunities; plan events; approve outreach; progress partnership; assign follow-up;
resolve documentation or eligibility gaps.

**Capabilities and dependencies:** CRM, Contact Management, Campaign Management,
Outreach, Calendar and Meetings, Documents, Knowledge, Opportunity or Partnership
Management, Analytics, consent policy, and Workflow Engine.

**Signals and KPIs:** Institution engagement; program interest; event registrations and
attendance; response rate; application or placement progression where applicable;
partnership stage; document completeness; follow-up SLA; regional coverage.

**Work queues:** Institution follow-up; event preparation; document review; unanswered
inquiry; stakeholder mapping; program matching; partnership approval; placement or
engagement exception.

**Panels:** Institution profile; stakeholder map; program and opportunity matcher;
engagement timeline; event board; applicant or participant aggregate where authorized;
partnership pipeline; document checklist.

**Commands:** Add institution; assign relationship owner; create engagement plan;
schedule event; approve outreach; record attendance; request document; match program;
advance partnership; create follow-up or escalation.

**What AI capabilities assist there?** Produce institution briefs; summarize engagement; suggest program
matches; draft approved outreach; identify missing stakeholders; summarize event
feedback. AI cannot make admissions, eligibility, placement, funding, or partnership
approval decisions.

**Permissions and approvals:** Student, applicant, and participant data uses purpose and
field-level access. Institution users see only explicitly shared records. Bulk outreach,
data export, and consequential decisions require appropriate approval and evidence.

**Degraded states:** Event connector failure preserves internal schedules and flags
sync status. Missing consent blocks individual outreach. Matching failure offers manual
search without hiding criteria. Sensitive-data projection failure falls back to
institution-level aggregates.

**Extension points:** Program catalog; eligibility rule; student-information-system
adapter; event provider; matching model; placement workflow; institution portal panel.

```text
+----------------------------------------------------------------------------------+
| UNIVERSITY WORKSPACE | Institution | Program | Cycle | Region                    |
+----------------------+--------------------------------------+--------------------+
| Engagement queues    | Institution timeline / events / plans | Stakeholders       |
| follow-up / documents| programs / partnership progression    | consent / evidence |
+----------------------+--------------------------------------+--------------------+
| AI institution brief | Program matching | Approved engagement commands           |
+----------------------------------------------------------------------------------+
```

## 4.10 Government Workspace

**Purpose:** Operate government programs, institutional engagements, or cases under
explicit jurisdiction, classification, retention, approval, and evidence controls.

**Who uses it?** Authorized government operators, program managers, supervisors,
records officers, auditors, legal or policy reviewers, and approved external
participants.

**What decisions happen there?** Accept or route case or program work; determine evidence completeness;
authorize outreach or release; resolve policy exception; assign accountable officer;
close, retain, or place records on hold.

**Capabilities and dependencies:** Government Program/Case Management, CRM where
authorized, Documents, Knowledge, Workflow Engine, sovereign identity, Authorization,
Audit Logs, evidence service, records management, notifications, and approved
integrations.

**Signals and KPIs:** Caseload; SLA; evidence completeness; approval age; unresolved
policy exceptions; records nearing retention action; jurisdiction conflicts; access
exceptions; service outcomes using approved aggregate measures.

**Work queues:** New intake; assignment; evidence gap; supervisory approval; policy
exception; release review; retention action; legal hold; failed integration; audit
request.

**Panels:** Classification banner; program or case posture; evidence ledger; approval
chain; jurisdiction and policy panel; contact or institution context; timeline; records
schedule; service-level status.

**Commands:** Accept and assign; request evidence; record determination; submit
supervisory review; approve or reject within authority; authorize communication;
generate controlled package; close; retain; transfer; legal hold.

**What AI capabilities assist there?** Summarize permitted records with citations; identify evidence gaps;
retrieve policy; compare a proposed action with rules; draft internal notes or approved
communications. AI cannot make legal determinations, approve release, change
classification, close cases, or perform autonomous external communication.

**Permissions and approvals:** Default deny. Access requires tenant, agency,
jurisdiction, role, purpose, classification, and case/program scope. Export is disabled
by default. High-impact actions require policy receipts and separation of duty.
Cross-jurisdiction search is unavailable unless explicitly authorized.

**Degraded states:** If authorization, evidence, records, or audit services are
unavailable, mutating and release commands fail closed. Read access may use an approved
sealed snapshot with visible timestamp. AI is disabled whenever grounding permissions
or citation integrity cannot be proven.

**Extension points:** Program pack; jurisdiction policy; evidence type; records schedule;
sovereign identity adapter; controlled export workflow; agency-specific panel; approved
notification channel.

```text
+----------------------------------------------------------------------------------+
| GOVERNMENT WORKSPACE | CLASSIFICATION | Jurisdiction | Program/Case | Purpose     |
+----------------------+--------------------------------------+--------------------+
| Governed work queues | Program or case posture and timeline  | Policy/evidence    |
| intake / review / SLA| records / approvals / determinations  | access / retention |
+----------------------+--------------------------------------+--------------------+
| AI with citations or disabled | Audit receipt | Controlled commands              |
+----------------------------------------------------------------------------------+
```

## 4.11 Operations Workspace

**Purpose:** Give platform, security, integration, and tenant operators a shared
operational picture for health, incident response, recovery, controlled change, and
production evidence.

**Who uses it?** Site reliability engineers, platform operations, integration support,
security operations, database operations, tenant administrators, release managers, and
incident commanders.

**What decisions happen there?** Acknowledge and classify incident; assign ownership; isolate a failing
dependency; replay or quarantine work; scale or drain runtime; disable connector or
capability; approve change; restore service; close incident with evidence.

**Capabilities and dependencies:** Observability, Workflow Engine, Integration Layer,
Notification Layer, runtime control plane, tenant administration, plugin registry,
Audit Logs, deployment platform, secrets/configuration, backup and recovery.

**Signals and KPIs:** Availability; latency; error rate; saturation; queue depth;
workflow age; dead-letter backlog; connector freshness; notification failures; tenant
impact; security alerts; deployment health; backup and replication status; recovery
objectives.

**Work queues:** Active incidents; unacknowledged alerts; failed workflows; dead letters;
stale connectors; tenant-impact reports; change approvals; certificate or secret expiry;
backup failures; post-incident actions.

**Panels:** Service map; health and golden signals; incident room; workflow and queue
inspector; connector health; tenant impact; recent changes; trace and log context;
runbook and recovery evidence; capability lifecycle.

**Commands:** Acknowledge; assign incident role; silence with expiry; scale; drain;
restart through orchestrator; pause workflow; replay item; quarantine item; disable
connector; rotate credential through approved path; rollback; open change; restore;
resolve with evidence.

**What AI capabilities assist there?** Summarize incident timeline; correlate signals and recent changes;
retrieve runbook; suggest probable causes and diagnostic steps; draft status updates and
post-incident review. AI cannot execute production commands, silence alerts, rotate
secrets, approve changes, or close incidents.

**Permissions and approvals:** Read access, tenant support, incident command, production
operation, security operation, and change approval are separate roles. Dangerous
commands require reason, scoped target, preview, re-authentication where appropriate,
approval, and immutable receipt.

**Degraded states:** The workspace uses independent control-plane dependencies and
read-only cached health where safe. If audit or authorization is unavailable, production
mutations fail closed. If observability is partial, coverage gaps are explicit and the
incident cannot be marked fully resolved without required evidence.

**Extension points:** Telemetry provider; incident workflow; runbook source; connector
health adapter; deployment controller; queue inspector; tenant-impact model; security
alert provider; recovery action.

```text
+----------------------------------------------------------------------------------+
| OPERATIONS WORKSPACE | Platform state | Incidents | Change window                |
+----------------------+--------------------------------------+--------------------+
| Operational queues   | Service health / workflows / changes  | Incident context   |
| alerts / DLQ / expiry| connectors / tenants / recovery       | traces / runbooks  |
+----------------------+--------------------------------------+--------------------+
| AI incident summary | Approval and audit | Controlled production commands        |
+----------------------------------------------------------------------------------+
```

## 5. Cross-workspace handoff rules

Workspaces may hand work to one another, but they do not directly mutate each other's
state.

| From | To | Handoff artifact |
|---|---|---|
| Executive Command Center | Sales, Marketing, Campaign, Operations | intervention with owner, objective, due date, evidence, and success measure |
| Marketing Workspace | Campaign Workspace | approved campaign brief, audience intent, budget envelope, and measurement plan |
| Campaign Workspace | Outreach Workspace | approved audience, content, sequence policy, schedule, and exclusions |
| CRM Workspace | Sales or Outreach Workspace | corrected customer projection and consent status event |
| Sales Workspace | Proposal or Operations process | proposal request, exception request, or production support case |
| Knowledge Workspace | Any workspace | published knowledge reference with version and access policy |
| Partner, University, or Government Workspace | CRM/Knowledge/Documents | scoped record, document, or knowledge command through the owning capability |
| Operations Workspace | All workspaces | incident status, degraded dependency, recovery event, and safe-operating guidance |

Each handoff carries tenant, actor, correlation ID, source workspace, target capability,
record references, classification, due date, and audit metadata.

## 6. Personalization without fragmentation

Operators may reorder permitted panels, save filters, select density, pin queues, and set
notification preferences. They may not remove mandatory risk, classification, approval,
freshness, consent, or evidence controls.

Workspace defaults are layered:

```text
Platform baseline
  -> deployment profile
  -> tenant policy
  -> organizational role
  -> workspace configuration
  -> user preferences
```

Higher layers may narrow authority but cannot grant authority absent from lower-level
policy.

## 7. Attachability and acceptance criteria

A capability can contribute to a workspace only when it declares:

- a versioned panel or queue contract;
- required permissions and data classification;
- read-projection endpoint or event projection;
- commands with policy, approval, idempotency, and audit metadata;
- empty, stale, degraded, and failure behavior;
- telemetry, freshness, and support ownership;
- accessibility metadata;
- AI tools and grounding sources, if any;
- compatibility with the workspace shell version.

Phase 4 acceptance criteria:

1. All 11 workspaces can load with only their required capabilities enabled.
2. Missing optional capabilities degrade their panels without failing the workspace.
3. Every displayed command is re-authorized by the backend.
4. Every consequential command produces a durable audit receipt.
5. Live updates cannot reveal records outside the current scope.
6. AI receives only permission-filtered context and cannot execute privileged commands.
7. Stale, partial, unauthorized, and failed states are distinguishable without relying
   only on color.
8. A handoff produces a traceable artifact rather than an invisible cross-module write.
9. Mandatory governance panels cannot be removed through personalization.
10. Each workspace supports keyboard navigation and responsive layouts without hiding
    critical evidence or action status.
