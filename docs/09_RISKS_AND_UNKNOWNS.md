# 9. Risks and Unknowns

## Risk register

| ID | Risk | Likelihood | Impact | Mitigation / decision |
|---|---|---:|---:|---|
| R1 | SETU and BHIV contracts are not yet fixed | High | High | use ports/manifests; run an early host-embedding and token-exchange spike |
| R2 | premature microservices multiply operational failure modes | Medium | High | modular monolith baseline; extraction triggers and architecture review |
| R3 | cross-tenant data leakage through query, cache, search, analytics, event, or AI context | Medium | Critical | tenant context everywhere, row policies, partitioned caches/topics, adversarial tenancy tests |
| R4 | social and messaging APIs are unavailable or limited for a tenant | High | Medium | capability detection, graceful degradation, manual workflow, provider approval checklist |
| R5 | AI suggestions are treated as authoritative | Medium | Critical | AI gateway, recommendation-only contract, domain revalidation, explicit approvals, evidence |
| R6 | consent or jurisdiction rules are violated during outreach | Medium | Critical | centralized eligibility check, policy-as-code, channel suppression, immutable evidence |
| R7 | duplicate or irreversible connector actions | Medium | High | idempotency, provider lookup before retry, workflow receipts, reconciliation |
| R8 | event schema drift breaks consumers | Medium | High | AsyncAPI/schema registry, compatibility CI, consumer-first change, deprecation windows |
| R9 | plugin expands authority or destabilizes core | Medium | Critical | signed manifests, permission review, isolation, kill switch, no arbitrary in-process third-party code |
| R10 | analytics metrics disagree across workspaces | High | High | governed semantic catalog, metric owner/version, freshness and source display |
| R11 | customer-specific customization forks the product | High | High | configuration/workflow/policy extensions first; strict core extension contracts |
| R12 | on-prem/air-gap support overwhelms delivery | Medium | High | supported platform matrix, offline bundle automation, separate lifecycle cost model |
| R13 | workflow history or event retention grows without control | Medium | Medium | archival, retention tiers, continue-as-new/compaction strategy, capacity tests |
| R14 | database remains shared after scale/isolation thresholds | Medium | High | cell architecture, tenant tiering, extraction and partition triggers |
| R15 | unclear system-of-record causes synchronization conflict | High | High | per-field ownership matrix, conflict states, reconciliation and steward queue |
| R16 | audit/evidence captures sensitive payload unnecessarily | Medium | High | hash/reference by default, classification-aware evidence, redaction and retention |
| R17 | external dependency outage blocks core workflows | High | Medium | durable retry, circuit breakers, cached reference data, degraded mode |
| R18 | government records/retention requirements differ by jurisdiction | High | High | deployment-specific policy packs and legal discovery before implementation |
| R19 | operator workspaces become overloaded dashboards | Medium | Medium | decision-centric design, role research, task queues, progressive disclosure |
| R20 | platform team becomes bottleneck for every capability | Medium | High | capability templates, self-service contracts, paved road, ownership and SLO model |

## Unknowns requiring stakeholder answers

### Business and product

- Which vertical is first: general enterprise, partner ecosystem, university, or
  government?
- What are the first three commercial journeys that must run end to end?
- Which system owns customer, product, price, inventory/resource, invoice, and task data?
- Are partner, university, and government workspaces product editions or tenant
  configurations?
- Which actions have financial, legal, brand, regulatory, or reputational impact?

### SETU and BHIV

- How does SETU embed modules: iframe, route mount, web component, microfrontend, or
  external link?
- What identity/token exchange and tenant context does SETU provide?
- What is the Capability Fabric manifest and lifecycle contract?
- What APIs do Agentic Fabric, Governance, Evidence, Replay, Voice, Knowledge, and
  Observability expose?
- Are MDU/TMS-style lineage and convergence services mandatory for every action or only
  governed classes?

### Security and compliance

- Required jurisdictions and data residency?
- Required data classifications, retention periods, legal holds, and deletion policy?
- Required compliance frameworks and government standards?
- Is customer-managed encryption required?
- Are production support operators allowed to access tenant payloads?
- Which AI providers/data classes are approved?

### Reliability

- Availability targets by capability?
- RPO/RTO by tenant tier?
- Maximum acceptable connector staleness?
- Peak tenants, users, records, events, campaigns, messages, and document sizes?
- Is active-active regional operation required?

### Integration

- Exact Artha, Sampada, Niyantran, and Logistics contracts?
- Which email, calendar, voice, signature, and messaging providers are first?
- Does the platform import historical data, continuously synchronize, or both?
- Are bulk file and offline exchange required in the first release?

## Assumptions made in v1

1. SETU and BHIV can consume versioned HTTP/event contracts.
2. The Identity Service can provide OIDC-compatible identity or token exchange.
3. Governance and Evidence Services can return durable decision/reference identifiers.
4. PostgreSQL-compatible storage is acceptable across deployment profiles.
5. Containers are acceptable for enterprise/on-prem installation.
6. External social/messaging actions require explicit tenant authorization.
7. AI is optional per tenant and may be disabled.
8. The first release does not require independent deployment of every domain module.

## Decision log

| Decision | Status | Review trigger |
|---|---|---|
| modular monolith first | accepted for v1 | team scale, isolation, or workload trigger |
| durable workflow engine | recommended | final build-vs-buy evaluation |
| event-driven propagation | accepted | broker selection |
| PostgreSQL source of truth | recommended | scale/residency benchmark |
| OpenAPI + AsyncAPI + CloudEvents | recommended | ecosystem contract review |
| AI gateway with no direct authority | mandatory | governance approval only |
| signed capability manifests | mandatory | Capability Fabric contract |
| three tenant isolation tiers | recommended | product packaging and compliance review |

## Spikes before implementation

1. SETU workspace embedding and identity/token exchange.
2. Contact -> Lead -> Opportunity -> Proposal vertical slice.
3. Transactional outbox and idempotent event consumer.
4. Durable approval workflow with restart/replay.
5. Shared-tenant row/search/cache/event isolation test.
6. One OAuth connector with webhook + incremental reconciliation.
7. Capability manifest discovery and tenant enable/disable.
8. Evidence bundle and SHAKTI/Parikshak handoff for a proposal send.
9. Air-gapped installation on the minimum supported platform.

