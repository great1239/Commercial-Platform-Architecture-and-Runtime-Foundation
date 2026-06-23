# Commercial Intelligence and Operations Platform

Production architecture package for the Pratham Commercial Platform Engineering assignment.

The platform is designed to operate in three modes without changing its domain contracts:

1. Standalone multi-tenant SaaS.
2. A SETU ERP module.
3. A plug-and-play capability inside the BHIV + TANTRA ecosystem.

## Architecture thesis

Start as a modular monolith with enforceable bounded contexts, a durable workflow engine,
an event backbone, and contract-first integration ports. Extract a module into a service
only when scale, data sovereignty, failure isolation, or team ownership justifies it.

The design separates:

- experience plane: operator workspaces and embeddable UI;
- domain plane: CRM, sales, campaigns, outreach, documents, and analytics;
- automation plane: workflows, approvals, notifications, and scheduled jobs;
- integration plane: ERP, productivity, social, voice, and knowledge adapters;
- platform control plane: identity, tenants, policy, configuration, and module registry;
- trust plane: audit, governance, evidence, replay, and production readiness;
- data plane: transactional, cache, search, object, event, and analytical stores.

Phase 1 maps 43 logical platform modules across commercial foundation, demand and
marketing, revenue and sales, customer lifecycle, intelligence and productivity, and
platform control and trust.

## Quick reading path

Start with the [Final Submission Index](SUBMISSION_INDEX.md), followed by the
[Architecture Quick Reference](docs/00_ARCHITECTURE_QUICK_REFERENCE.md).
It summarizes the major flows with clean text diagrams and compact tables. The numbered
documents remain the detailed reference.

## Deliverables

| Assignment deliverable | Artifact |
|---|---|
| 1. Platform Capability Map | [docs/01_PLATFORM_CAPABILITY_MAP.md](docs/01_PLATFORM_CAPABILITY_MAP.md) |
| 2. Overall System Architecture | [docs/02_OVERALL_SYSTEM_ARCHITECTURE.md](docs/02_OVERALL_SYSTEM_ARCHITECTURE.md) |
| 3. Modular Capability Architecture | [docs/03_MODULAR_CAPABILITY_ARCHITECTURE.md](docs/03_MODULAR_CAPABILITY_ARCHITECTURE.md) |
| 4. Workspace Architecture | [docs/04_WORKSPACE_ARCHITECTURE.md](docs/04_WORKSPACE_ARCHITECTURE.md) |
| 5. Integration Architecture | [docs/05_INTEGRATION_ARCHITECTURE.md](docs/05_INTEGRATION_ARCHITECTURE.md) |
| 6. Runtime Architecture | [docs/06_RUNTIME_ARCHITECTURE.md](docs/06_RUNTIME_ARCHITECTURE.md) |
| 7. Deployment Blueprint | [docs/07_DEPLOYMENT_BLUEPRINT.md](docs/07_DEPLOYMENT_BLUEPRINT.md) |
| 8. Recommended Technology Stack | [docs/08_RECOMMENDED_TECHNOLOGY_STACK.md](docs/08_RECOMMENDED_TECHNOLOGY_STACK.md) |
| 9. Risks and Unknowns | [docs/09_RISKS_AND_UNKNOWNS.md](docs/09_RISKS_AND_UNKNOWNS.md) |
| 10. Commercial Platform Architecture v1 | [COMMERCIAL_PLATFORM_ARCHITECTURE_V1.md](COMMERCIAL_PLATFORM_ARCHITECTURE_V1.md) |

Supporting artifacts:

- [SUBMISSION_INDEX.md](SUBMISSION_INDEX.md)
- [docs/00_ARCHITECTURE_QUICK_REFERENCE.md](docs/00_ARCHITECTURE_QUICK_REFERENCE.md)
- [REVIEW_PACKET.md](REVIEW_PACKET.md)
- [VALIDATION_REPORT.md](VALIDATION_REPORT.md)
- [docs/10_API_EVENT_AND_PLUGIN_CONTRACTS.md](docs/10_API_EVENT_AND_PLUGIN_CONTRACTS.md)
- [docs/11_SOURCE_ALIGNMENT.md](docs/11_SOURCE_ALIGNMENT.md)
- [docs/12_ARCHITECTURE_DIAGRAM_CATALOG.md](docs/12_ARCHITECTURE_DIAGRAM_CATALOG.md)
- [docs/13_EVALUATION_CRITERIA_TRACEABILITY.md](docs/13_EVALUATION_CRITERIA_TRACEABILITY.md)
- [contracts/capability-manifest.schema.json](contracts/capability-manifest.schema.json)
- [contracts/event-envelope.schema.json](contracts/event-envelope.schema.json)
- [contracts/commercial-platform.openapi.yaml](contracts/commercial-platform.openapi.yaml)
- [contracts/commercial-platform.asyncapi.yaml](contracts/commercial-platform.asyncapi.yaml)
- [manifests/capability-catalog.json](manifests/capability-catalog.json)
- [manifests/platform-module-index.json](manifests/platform-module-index.json)
- [manifests/architecture-layer-index.json](manifests/architecture-layer-index.json)
- [manifests/capability-boundary-index.json](manifests/capability-boundary-index.json)
- [manifests/workspace-index.json](manifests/workspace-index.json)
- [manifests/integration-index.json](manifests/integration-index.json)
- [manifests/runtime-area-index.json](manifests/runtime-area-index.json)
- [manifests/deployment-model-index.json](manifests/deployment-model-index.json)
- [manifests/proposal-management.manifest.json](manifests/proposal-management.manifest.json)

## Verification

Run:

```powershell
python tests/verify_submission.py
```

The verifier checks required files, required assignment sections, capability coverage,
integration coverage, deployment models, and the machine-readable JSON contracts.
