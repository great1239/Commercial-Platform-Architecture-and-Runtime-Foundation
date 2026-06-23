# 8. Recommended Technology Stack

## Selection posture

The stack favors open contracts and deployability across managed cloud, enterprise,
on-premises, and air-gapped environments. Product teams should pin versions only after
compatibility, support, security, and deployment-profile testing.

| Concern | Default recommendation | Why | Alternative |
|---|---|---|---|
| Workspace web | TypeScript, React, Next.js | mature component ecosystem, server rendering/BFF options, embeddable routes | React + Vite for simpler pure SPA deployments |
| Design system | shared React component library, Storybook, design tokens | consistent workspace composition and host embedding | web components for cross-framework consumers |
| Backend APIs | Python 3.12+ with FastAPI | clear contracts, strong validation, AI/data ecosystem, rapid domain development | Kotlin/Spring or .NET for enterprise standardization |
| High-throughput connector runtime | Go when required | low footprint and strong concurrency | keep Python until profiling proves need |
| Transactional database | PostgreSQL | transactions, JSON, full-text options, mature HA, row-level policies | managed compatible service by deployment |
| ORM/migrations | SQLAlchemy 2 + Alembic | explicit unit-of-work and migration ecosystem | Django ORM if adopting Django |
| Cache/rate limit | Redis-compatible service | mature cache primitives and distributed counters | in-memory only for single-node local profile |
| Durable workflow | Temporal | durable event history, retry/timer semantics, replay-based recovery | Camunda for BPMN-heavy business ownership |
| Event broker | Kafka-compatible broker | durable streams, partitions, ecosystem | Redpanda for simpler operations; managed cloud broker |
| API specification | OpenAPI 3.1 for initial tooling compatibility | contract generation, validation, ecosystem support | evaluate OpenAPI 3.2 after toolchain verification |
| Event specification | AsyncAPI 3.x + CloudEvents envelope | machine-readable message contracts and portable event metadata | provider-native schema registry only when required |
| Identity | BHIV Identity Service; Keycloak-compatible OIDC fallback | federation, SSO, fine-grained application authorization | enterprise Entra/Okta federation |
| Policy | OPA-compatible policy service plus application permission model | centralized, testable policy decisions | Cedar-compatible policy if ecosystem chooses it |
| Feature flags | OpenFeature SDK | provider-neutral runtime flag API | deployment-specific flag provider behind OpenFeature |
| Secrets | managed secret service or Vault-compatible system | short-lived credentials, audit, encryption services | Kubernetes secrets only for low-risk local profile |
| Object storage | S3-compatible API | portable documents, media, evidence, versions | Azure Blob/GCS behind adapter |
| Search | OpenSearch | full text, filters, analytics, optional vector search | PostgreSQL search for initial small scale |
| Analytics | object/lakehouse + dbt + BI tool | separates operational and analytical workloads | PostgreSQL read models for MVP |
| Observability | OpenTelemetry, Prometheus, Grafana, log backend | vendor-neutral traces/metrics/logs and portable operations | managed observability with OTel ingestion |
| Gateway | Envoy/Kong/managed API gateway | routing, mTLS, quotas, policy integration | Kubernetes Gateway API ingress |
| Containers | OCI images | portable build and supply-chain tooling | platform-native package only when necessary |
| Orchestration | Kubernetes | common substrate across cloud/on-prem profiles | managed container apps for SaaS-only early phase |
| Infrastructure | Terraform/OpenTofu, Helm/Kustomize | repeatable multi-environment deployment | provider-native IaC when mandated |
| CI/CD | GitHub Actions plus protected environments | repository integration and evidence | enterprise CI platform |

## Why durable workflow

Commercial operations contain waits, human approvals, retries, provider outages,
schedules, and compensation. A durable workflow system stores execution history and can
reconstruct state after process or infrastructure failure. This is a better fit than
encoding long-running state in ad hoc cron jobs and database status flags.

Reference: [Temporal Workflow documentation](https://docs.temporal.io/workflows).

## Why PostgreSQL row policies are defense in depth

PostgreSQL row security can restrict which rows a role can read or modify and defaults to
deny when row security is enabled but no policy permits access. CIOP should still enforce
tenant context in the application; database policy is a second boundary, not the only
one.

Reference: [PostgreSQL Row Security Policies](https://www.postgresql.org/docs/current/ddl-rowsecurity.html).

## Why OpenTelemetry

OpenTelemetry provides a common model and tooling for traces, metrics, logs, context
propagation, and semantic conventions. That portability matters across SaaS, sovereign,
on-premises, and air-gapped deployments.

Reference: [What is OpenTelemetry?](https://opentelemetry.io/docs/what-is-opentelemetry/).

## Why policy and feature standards

- OPA separates policy decision from enforcement points and makes policy testable:
  [Open Policy Agent documentation](https://www.openpolicyagent.org/docs).
- OpenFeature gives applications a provider-neutral flag evaluation API:
  [OpenFeature introduction](https://openfeature.dev/docs/reference/intro/).

## Why OpenAPI, AsyncAPI, and CloudEvents

- OpenAPI describes HTTP interfaces and supports validation and client generation:
  [OpenAPI Specification](https://spec.openapis.org/oas/latest.html).
- AsyncAPI describes message-driven APIs independently of the transport:
  [AsyncAPI Specification](https://www.asyncapi.com/docs/reference/specification/latest).
- CloudEvents standardizes common event metadata:
  [CloudEvents](https://cloudevents.io/).

## Version policy

- Pin exact versions in lock files and deployment manifests.
- Support one active major contract and at least one previous major during migration,
  unless a security issue requires faster retirement.
- Apply security updates through tested patch/minor release lanes.
- Upgrade stateful services only after backup/restore and compatibility rehearsal.
- Air-gapped releases include signed packages, checksums, SBOM, migration notes, and
  offline rollback/forward-fix instructions.

## Technology decisions intentionally deferred

- exact cloud provider;
- exact BI/lakehouse;
- exact identity provider when BHIV Identity is available;
- exact policy engine when Governance Service contract is available;
- Kafka vs Redpanda vs managed broker;
- OpenSearch vs PostgreSQL search for the first release;
- dedicated vector database, which is not justified until retrieval scale/quality proves
  the need;
- microfrontend framework, which is not justified for first-party modules at v1.

