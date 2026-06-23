# Phase 7 - Deployment Blueprint

## 1. Deployment objective

The Commercial Intelligence and Operations Platform (CIOP) supports six deployment
models without forking domain behavior or public contracts:

1. SaaS
2. Enterprise
3. Government
4. On-Premises
5. Hybrid Cloud
6. Air-Gapped Environments

Each profile changes infrastructure bindings, isolation, connectivity, operating
responsibility, and release method. Capability APIs, event contracts, workflows,
authorization semantics, audit obligations, and tenant context remain consistent.

## 2. Portable deployment contract

The application depends on interfaces rather than one cloud provider:

| Required service | Portable contract |
|---|---|
| Compute | OCI-compatible containers and Kubernetes-compatible orchestration |
| Transactional storage | PostgreSQL-compatible database |
| Object storage | S3-compatible API or approved adapter |
| Cache | Redis-compatible service |
| Event backbone | Kafka-compatible broker or contract adapter |
| Workflow | Durable workflow engine |
| Identity | OIDC/OAuth-compatible identity provider |
| Policy | Versioned authorization and policy decision interface |
| Secrets and keys | Secret-store and KMS/HSM interface |
| Search | Supported full-text/vector search adapter |
| Telemetry | OpenTelemetry-compatible logs, metrics, and traces |
| Audit and evidence | Append-only evidence and export contract |
| Artifact distribution | Signed OCI registry or signed offline bundle |

Deployment bindings may use managed cloud services, self-managed services, or approved
local substitutes. A binding must pass compatibility, performance, security, backup, and
recovery tests before production use.

## 3. Deployment decision model

Select a profile using:

- data residency, sovereignty, classification, and records obligations;
- acceptable shared infrastructure and tenant-isolation tier;
- external connectivity, egress, and provider availability;
- identity, key custody, and administrative control requirements;
- availability, RPO, RTO, latency, and performance objectives;
- customer versus vendor operating responsibility;
- release cadence and certification windows;
- local-system integration and disconnected-operation needs;
- AI provider and model-hosting restrictions;
- procurement, licensing, staffing, and total lifecycle cost.

```text
Can vendor-managed shared infrastructure satisfy policy?
  yes -> SaaS
  no
   |
   +-> Is managed cloud acceptable with dedicated isolation?
   |     yes -> Enterprise
   |
   +-> Are sovereign controls or public-sector certification required?
   |     yes -> Government
   |
   +-> Must runtime and data remain in customer facilities?
         |
         +-> Can secure cloud connectivity exist? yes -> Hybrid Cloud or On-Premises
         +-> No external connectivity permitted?    -> Air-Gapped Environment
```

The decision is policy-led, not preference-led. An organization may use multiple
profiles for different regions, subsidiaries, classifications, or workloads.

## 4. Shared deployment building blocks

Every profile contains, locally or through an approved managed service:

```text
Edge
  DNS / load balancing / WAF / ingress

Application
  workspace web / BFF / API / capability services

Async execution
  event broker / workflow engine / worker queues / scheduler

Data
  PostgreSQL / object storage / cache / search / analytics binding

Trust and control
  identity / authorization / configuration / secrets / capability registry

Operations
  logs / metrics / traces / audit / evidence / backup / recovery
```

Optional capabilities degrade when their external providers are unavailable. Core
identity, authorization, transactional data, workflow, audit, and recovery obligations
must have an approved local or managed binding.

## 5. Detailed deployment models

## 5.1 SaaS

**Deployment definition:** Vendor-operated multi-tenant service deployed in regional
cells. Tenants share selected infrastructure under logical isolation, quotas, encryption,
and policy controls. Larger or regulated tenants may be assigned to a dedicated SaaS
cell while retaining vendor-operated delivery.

**Best suited for:** Standard commercial customers seeking rapid onboarding, frequent
releases, elastic capacity, and minimal infrastructure ownership.

**Advantages:**

- Lowest infrastructure and operating cost per tenant.
- Fast onboarding and frequent centrally managed releases.
- Elastic pooled capacity and efficient utilization.
- Centralized monitoring, incident response, patching, backup, and recovery.
- Consistent security baseline and automated compliance evidence.
- Straightforward access to approved managed integrations and AI services.
- Regional cells can support residency and contain failures.

**Constraints:**

- Requires strong and continuously tested logical tenant isolation.
- Noisy-neighbor risk must be controlled with quotas, fair queues, and rate limits.
- Some regulated customers will reject shared compute or shared control planes.
- Regional service availability may limit residency choices.
- Customer-specific maintenance windows and deep infrastructure customization are
  difficult.
- Cross-tenant analytics requires de-identification, purpose limitation, and explicit
  policy.
- Vendor controls most operational and release decisions.

**Infrastructure needs:**

- Global or regional DNS, CDN, DDoS protection, WAF, and tenant-aware routing.
- Multiple regional availability zones and independently recoverable SaaS cells.
- Kubernetes-compatible compute with stateless web/API pools and queue-specific workers.
- Managed multi-zone PostgreSQL, object storage, Redis, event broker, workflow engine,
  search, and telemetry services.
- Tenant directory, cell router, capability registry, configuration service, feature
  flags, policy service, and secrets/KMS.
- Per-tenant database policies, object prefixes, cache keys, search filters, event ACLs,
  encryption policy, quotas, and telemetry access.
- Central CI/CD, signed artifact registry, software supply-chain controls, backup,
  point-in-time recovery, and cross-zone restore capability.

**Operating responsibility:** Vendor owns infrastructure, platform, releases, monitoring,
backup, recovery, and incident response. Customer owns user administration, tenant
configuration, data classification, connector grants, and business approvals.

**Release and recovery:** Progressive rollout by internal environment, cell, tenant
cohort, and capability flag. Cell-local faults are contained. Recovery uses multi-zone
failover, point-in-time restore, projection rebuild, event reconciliation, and controlled
traffic reopening.

```text
Global edge and tenant directory
  -> Region A
       -> SaaS Cell A1: tenant cohort
       -> SaaS Cell A2: tenant cohort
  -> Region B
       -> SaaS Cell B1: tenant cohort
  -> Regulated regional cell
```

## 5.2 Enterprise

**Deployment definition:** Vendor-managed or jointly operated dedicated deployment for
one enterprise, using dedicated data stores, encryption keys, capacity, network controls,
and optionally a dedicated cluster or cloud account/subscription.

**Best suited for:** Large organizations requiring stronger isolation, private
connectivity, enterprise identity federation, custom retention, predictable capacity, or
coordinated release windows.

**Advantages:**

- Dedicated data, keys, network boundaries, and compute capacity.
- Reduced noisy-neighbor and shared-infrastructure concerns.
- Easier enterprise SSO, SCIM, private DNS, VPN/private-link, and security-tool
  integration.
- Tenant-specific retention, residency, backup, recovery, and maintenance policy.
- Greater flexibility for custom connectors and performance tuning.
- Clearer cost and capacity attribution.
- Can retain a vendor-managed operational model.

**Constraints:**

- Higher infrastructure and support cost than shared SaaS.
- Fleet management becomes more complex as dedicated deployments grow.
- Release cadence must respect enterprise change windows and compatibility.
- Customer-specific integrations can create version and support variance.
- Private networking and customer dependencies complicate diagnosis.
- Dedicated does not automatically mean compliant; controls still require verification.
- Capacity may be less efficiently pooled.

**Infrastructure needs:**

- Dedicated namespace, virtual cluster, cluster, or cloud account/subscription according
  to required isolation.
- Dedicated PostgreSQL database or cluster, object storage boundary, encryption keys,
  backup policy, and recovery target.
- Dedicated or strongly partitioned broker, workflow queues, cache, search, and
  observability data.
- Enterprise IdP federation, optional SCIM, customer-managed keys where required, and
  privileged-access integration.
- Private link, VPN, private DNS, egress gateway, allowlists, and customer connector
  routes.
- Dedicated quotas, autoscaling bounds, performance baselines, SLO dashboards, and
  tenant-specific runbooks.
- Optional shared vendor management plane restricted to deployment metadata and health,
  with no tenant payload access unless explicitly authorized.

**Operating responsibility:** Defined through a responsibility matrix. Vendor normally
operates application and platform layers; the customer controls identity, network
approval, keys where selected, business configuration, and enterprise integrations.

**Release and recovery:** Releases use a customer-approved window, dedicated canary,
compatibility report, and rollback/forward-fix plan. Recovery targets and exercises are
tenant-specific, with private connectivity and customer dependencies included in tests.

```text
Enterprise edge and private connectivity
  -> Dedicated application cell
  -> Dedicated data and encryption boundary
  -> Enterprise identity, SIEM and local systems
  -> Optional metadata-only vendor management plane
```

## 5.3 Government

**Deployment definition:** Dedicated sovereign or government-authorized deployment with
jurisdictional hosting, restricted personnel and egress, controlled supply chain,
records management, enhanced audit, and certified change procedures.

**Best suited for:** Government agencies, public-sector programs, regulated national
infrastructure, and workloads with sovereignty, classification, records, accessibility,
or procurement obligations beyond standard enterprise requirements.

**Advantages:**

- Strong jurisdictional control and provable data residency.
- Dedicated infrastructure, keys, audit, evidence, and administrative boundaries.
- Explicit separation of duties and privileged-access governance.
- Controlled egress and reduced exposure to unapproved external services.
- Supports government records, retention, legal hold, and evidence requirements.
- Release and supply-chain controls can match agency certification processes.
- Can be deployed in sovereign cloud or government-operated facilities.

**Constraints:**

- Limited approved regions, providers, products, cryptography, and hardware choices.
- Longer procurement, security assessment, accreditation, and release timelines.
- External SaaS connectors, public AI APIs, and remote support may be prohibited.
- Personnel clearance, citizenship, location, or supervision restrictions may apply.
- Records, accessibility, language, archival, and evidence obligations add complexity.
- Controlled egress makes vulnerability feeds and package updates harder.
- Higher cost for dedicated operations, certification, continuity, and documentation.

**Infrastructure needs:**

- Government-approved sovereign cloud, community cloud, or agency data center.
- Dedicated account, cluster, cell, database, object store, broker, workflow, cache,
  search, observability, audit, and evidence services.
- Agency or sovereign identity federation, privileged-access management, HSM-backed
  keys, approved cryptographic modules, and certificate authority.
- Controlled egress gateway, domain allowlist, proxy inspection where required, and
  local alternatives for prohibited external services.
- Immutable audit archive, records schedule, legal hold, signed evidence export, and
  security operations integration.
- Approved artifact registry, signed images, SBOM/provenance, vulnerability mirror, and
  controlled promotion across security zones.
- Dedicated continuity environment, tested backups, recovery runbooks, and agency-
  approved RPO/RTO.

**Operating responsibility:** Government, accredited operator, vendor, or a shared model
as contractually defined. Administrative actions require jurisdiction, clearance,
purpose, approval, and immutable evidence.

**Release and recovery:** Releases occur in certified windows using approved artifacts
and reproducible evidence. Emergency changes follow a separate controlled path. Recovery
must preserve records, classification, key custody, chain of evidence, and agency
authorization before service reopening.

```text
Government-authorized edge
  -> Sovereign dedicated cell
  -> Local identity, keys, audit and records
  -> Restricted connector/egress zone
  -> Accredited operations and continuity environment
```

## 5.4 On-Premises

**Deployment definition:** CIOP application and required platform services run inside
customer-controlled facilities or private infrastructure. The customer controls network,
data, keys, capacity, and most operational access.

**Best suited for:** Organizations with strict locality requirements, substantial local
system dependencies, existing data-center operations, or policies that prohibit hosting
tenant data in vendor cloud.

**Advantages:**

- Customer controls infrastructure, network, data, keys, and administrative access.
- Direct low-latency connectivity to local ERP, files, identity, telephony, and devices.
- Supports strict residency and internal network segmentation.
- Can function without dependency on vendor-managed cloud services.
- Reuses approved customer infrastructure, monitoring, backup, and security tooling.
- Allows customer-specific capacity and maintenance planning.

**Constraints:**

- Hardware, network, Kubernetes, storage, database, certificates, backup, and availability
  are customer responsibilities unless separately managed.
- Infrastructure heterogeneity increases installation and support complexity.
- Upgrades are slower and version fragmentation is more likely.
- Vendor telemetry and remote troubleshooting may be restricted.
- Managed cloud assumptions require supported local substitutes.
- Capacity planning can be conservative and expensive.
- Customer skill and operational maturity directly affect reliability.

**Infrastructure needs:**

- Supported Kubernetes/OpenShift or equivalent container orchestration with ingress,
  load balancing, persistent volumes, DNS, and certificate automation.
- Highly available PostgreSQL, S3-compatible object storage, Redis, event broker,
  workflow engine, search, and observability stack.
- Local OIDC identity, policy service, secret store, KMS/HSM, audit archive, and evidence
  storage.
- Private OCI registry or import mechanism for signed images, charts, manifests, SBOM,
  and provenance.
- Infrastructure sizing for baseline and burst workload, storage growth, queue backlog,
  backup windows, and recovery.
- Customer-operated SIEM, alert routing, backup, point-in-time recovery, disaster-
  recovery location, and support bundle generation.
- Optional outbound support/telemetry channel governed by explicit approval.

**Operating responsibility:** Customer generally owns infrastructure and platform
operations; vendor owns application releases and support within the certified reference
architecture. The responsibility matrix must define patching, certificates, backup,
restore, incident response, database maintenance, and version support.

**Release and recovery:** Updates are pulled or imported, verified, staged, backed up,
and promoted through customer change control. Recovery uses customer infrastructure and
must be validated with the vendor's invariant and reconciliation tests.

```text
Customer network
  -> Customer edge and identity
  -> CIOP application namespaces
  -> Local data, workflow and trust services
  -> Local ERP, files and communication systems
  -> Customer monitoring, backup and recovery
```

## 5.5 Hybrid Cloud

**Deployment definition:** Runtime responsibilities are split between cloud and customer
infrastructure. Commonly, sensitive data, workflows, or connectors stay local while a
cloud plane provides management, selected user experience, analytics, or approved AI.

**Best suited for:** Organizations migrating gradually to cloud, retaining sensitive or
latency-critical systems locally, or requiring local data execution with selective
managed services.

**Advantages:**

- Keeps sensitive data and local-system connectors within customer boundaries.
- Uses managed cloud elasticity and operational services where policy permits.
- Enables phased migration instead of a single cutover.
- Supports low-latency local integration and optional cloud-scale analytics or AI.
- Can use outbound-only connectivity from the customer network.
- Allows workload placement by classification, cost, latency, and capability.

**Constraints:**

- Network partitions create stale control, delayed workflows, and reconciliation work.
- Split ownership complicates incident response and root-cause analysis.
- Data and metadata boundaries must be explicit to prevent prohibited transfer.
- Contract and version skew can break cross-site communication.
- End-to-end latency and availability depend on the link.
- Duplicate processing and unknown outcomes require careful idempotency.
- Operating and security cost may approach running two platforms.

**Infrastructure needs:**

- Cloud control/management plane and one or more local data-plane clusters.
- Outbound mTLS tunnel, private link, VPN, or message relay with certificate rotation and
  explicit allowlists.
- Local transactional database, durable workflow, queue/broker, object store, connector
  gateway, secrets, and policy cache for disconnected operation where required.
- Cloud tenant directory, artifact registry, configuration, license/capability metadata,
  optional analytics, and approved AI services.
- Data-classification gateway defining which payloads, aggregates, metadata, logs, and
  traces may cross the boundary.
- Store-and-forward queues, idempotency, checkpoints, clock handling, contract
  negotiation, and deterministic reconciliation after reconnection.
- Unified but access-controlled observability and incident ownership across both sites.

**Operating responsibility:** Vendor usually owns cloud services; customer owns local
infrastructure and network; connector, identity, recovery, and incident responsibilities
are shared. Every cross-boundary service needs one named owner.

**Release and recovery:** Cloud and local releases remain compatible across a defined
version window. The local plane can continue approved operations during disconnection.
Reconnection first validates identity, policy, contract versions, cursors, and clocks,
then reconciles queued work before normal synchronization.

```text
Cloud plane
  tenant directory / configuration / optional analytics and AI
              ^
              | outbound secure channel
              v
Local data plane
  domain data / workflows / connectors / local policy and queue
              ^
              |
Customer identity, ERP, files, voice and internal systems
```

## 5.6 Air-Gapped Environments

**Deployment definition:** All required application, data, identity, control,
observability, update, AI, and recovery services operate inside an isolated environment
with no direct external network connectivity.

**Best suited for:** Classified, defense, critical infrastructure, research, or highly
restricted environments where online dependency and remote administration are
prohibited.

**Advantages:**

- Maximum local control over data, compute, identity, keys, and operations.
- No direct exposure to internet service outages or external provider compromise.
- Supports classified and highly restricted network zones.
- Deterministic local runtime with no hidden cloud dependency.
- Offline import/export can be governed as a formal evidence-producing process.

**Constraints:**

- No assumption of cloud identity, public AI, SaaS connectors, online licensing,
  telemetry, vulnerability feeds, time services, or package registries.
- Updates, certificates, threat intelligence, support artifacts, and licenses require
  physical or controlled transfer.
- External communication integrations are unavailable unless a separately approved
  guarded gateway exists.
- Vulnerability remediation and vendor support are delayed.
- Local substitutes are required for every mandatory platform service.
- Hardware capacity must cover peak load and recovery without cloud bursting.
- Offline operating procedures and trained local staff increase lifecycle cost.

**Infrastructure needs:**

- Offline Kubernetes/container platform, load balancer, DNS, certificate authority, and
  synchronized trusted time source.
- Local PostgreSQL HA, object storage, Redis, event broker, workflow engine, search,
  analytics where needed, and full observability.
- Local OIDC identity, policy engine, secret store, HSM/KMS, audit archive, evidence
  service, artifact registry, and backup infrastructure.
- Signed installation/update media containing images, charts, manifests, migrations,
  SBOM, provenance, vulnerability report, license material, and verification tooling.
- Two-person controlled import station with malware scanning, signature verification,
  quarantine, approval, and transfer evidence.
- Deterministic export packages with classification review, encryption, signatures,
  chain of custody, and approved removable media or cross-domain solution.
- Local AI model runtime and retrieval stack, or AI capabilities disabled by profile.
- Separate offline recovery environment or media, tested bare-metal/cluster restoration,
  and locally approved RPO/RTO.

**Operating responsibility:** Accredited local operators own day-to-day operation,
security, backup, recovery, certificate, artifact import, and incident response. Vendor
support is delivered through approved offline evidence and update packages.

**Release and recovery:** Releases are assembled reproducibly outside, signed, scanned,
transferred, re-verified inside, staged, and promoted through local approval. Recovery
must not depend on internet access, vendor secrets, or unavailable license servers.

```text
External build and support zone
  -> signed and scanned transfer package
  -> controlled import and quarantine
  -> offline artifact registry
  -> isolated CIOP runtime and local services
  -> controlled evidence export when approved
```

## 6. Deployment comparison

| Characteristic | SaaS | Enterprise | Government | On-Premises | Hybrid Cloud | Air-Gapped |
|---|---|---|---|---|---|---|
| Primary operator | Vendor | Vendor/shared | Accredited/shared | Customer | Shared | Local accredited team |
| Isolation | Logical/cell | Dedicated tenant boundary | Sovereign dedicated | Customer boundary | Split boundary | Fully isolated |
| Data location | Vendor regions | Selected region/account | Approved jurisdiction | Customer facility | Split by policy | Isolated facility |
| Release control | Vendor progressive | Coordinated | Certified window | Customer change control | Coordinated across planes | Manual controlled transfer |
| External connectivity | Broad, policy-controlled | Private and approved | Restricted egress | Customer-controlled | Required secure link | None |
| Managed AI | Available when approved | Private/dedicated option | Approved or local | Local/private or approved endpoint | Placement by policy | Local or disabled |
| Elasticity | Highest | High within dedicated bounds | Planned/dedicated | Customer capacity | Cloud plus local bounds | Fixed local capacity |
| Central support | Full | High | Restricted | Limited/approved | Partial | Offline only |
| Relative lifecycle cost | Lowest | Higher | High | Customer plus vendor | High | Highest |

## 7. Infrastructure sizing inputs

Sizing is based on measurable workload rather than tenant count alone:

- concurrent workspace users and API request rate;
- event, workflow, notification, and connector throughput;
- largest campaigns, imports, documents, and exports;
- database size, write rate, retention, and growth;
- object-storage volume and legal retention;
- search corpus, query volume, and indexing delay;
- analytics freshness and batch windows;
- AI request rate, model placement, token/compute demand, and concurrency;
- tenant fairness and dedicated-capacity commitments;
- outage backlog and recovery catch-up rate;
- backup duration, restore throughput, RPO, and RTO.

Every profile has minimum, expected, peak, degraded, and recovery-capacity estimates.

## 8. Kubernetes and service layout

```text
ciop-system         operators, capability registry, configuration, policy, certificates
ciop-edge           ingress, gateway, BFF, public webhook receiver
ciop-core           commercial core APIs and first-party capabilities
ciop-workflow       workflow service, schedules and domain workers
ciop-connectors     connector workers, provider queues and egress controls
ciop-data           self-managed data services where managed bindings are unavailable
ciop-observability  collectors, metrics, logs, traces, dashboards and alert routing
ciop-trust          audit, evidence, lineage and replay services
```

Namespace separation alone is not a dedicated security boundary. Profiles requiring
strong isolation use separate clusters, accounts/subscriptions, networks, data stores,
keys, or physical environments.

## 9. Release distribution by model

| Model | Artifact delivery | Rollout |
|---|---|---|
| SaaS | Vendor registry and automated pipeline | Cell and tenant cohort canary |
| Enterprise | Vendor/private registry | Customer-coordinated canary |
| Government | Approved sovereign registry or controlled promotion | Certified change window |
| On-Premises | Customer registry or signed import bundle | Customer staging then production |
| Hybrid Cloud | Cloud registry plus signed local synchronization | Compatible staged rollout across planes |
| Air-Gapped | Signed offline media and local registry | Manual verified promotion |

All artifacts are immutable and signed, include SBOM and provenance, and are checked for
contract and migration compatibility.

## 10. Backup and disaster recovery by model

| Model | Recovery approach |
|---|---|
| SaaS | Multi-zone service, cell restore/failover, centrally rehearsed recovery |
| Enterprise | Dedicated restore/failover with tenant-specific objectives |
| Government | Sovereign continuity site and agency-approved evidence/reopening |
| On-Premises | Customer-operated backups and recovery site using certified procedures |
| Hybrid Cloud | Independent cloud/local recovery plus queue and state reconciliation |
| Air-Gapped | Fully local/offline restore media and isolated recovery environment |

Recovery always validates identity, keys, tenant routing, policy versions, database
invariants, object hashes, workflow state, outbox/inbox positions, connector unknown
outcomes, audit integrity, and critical user journeys before writes reopen.

## 11. Phase 7 acceptance criteria

1. All six deployment models explicitly define advantages, constraints, and
   infrastructure needs.
2. Domain, API, event, workflow, authorization, and audit contracts remain portable.
3. Every model has an accountable operating and recovery owner.
4. Managed-service bindings have tested local or alternate implementations where the
   profile requires them.
5. Shared profiles enforce tenant isolation and resource fairness.
6. Dedicated profiles isolate data, keys, network, capacity, backup, and telemetry as
   required.
7. Hybrid deployments define data boundaries and continue approved work during network
   interruption.
8. Air-gapped deployments have no hidden online dependency.
9. Every release artifact is immutable, signed, traceable, and compatibility checked.
10. Backup and recovery are exercised in the target deployment topology.
