from __future__ import annotations

import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

REQUIRED_FILES = [
    "README.md",
    "SUBMISSION_INDEX.md",
    "REVIEW_PACKET.md",
    "VALIDATION_REPORT.md",
    "COMMERCIAL_PLATFORM_ARCHITECTURE_V1.md",
    "docs/00_ARCHITECTURE_QUICK_REFERENCE.md",
    "docs/01_PLATFORM_CAPABILITY_MAP.md",
    "docs/02_OVERALL_SYSTEM_ARCHITECTURE.md",
    "docs/03_MODULAR_CAPABILITY_ARCHITECTURE.md",
    "docs/04_WORKSPACE_ARCHITECTURE.md",
    "docs/05_INTEGRATION_ARCHITECTURE.md",
    "docs/06_RUNTIME_ARCHITECTURE.md",
    "docs/07_DEPLOYMENT_BLUEPRINT.md",
    "docs/08_RECOMMENDED_TECHNOLOGY_STACK.md",
    "docs/09_RISKS_AND_UNKNOWNS.md",
    "docs/10_API_EVENT_AND_PLUGIN_CONTRACTS.md",
    "docs/11_SOURCE_ALIGNMENT.md",
    "docs/12_ARCHITECTURE_DIAGRAM_CATALOG.md",
    "docs/13_EVALUATION_CRITERIA_TRACEABILITY.md",
    "contracts/capability-manifest.schema.json",
    "contracts/event-envelope.schema.json",
    "contracts/commercial-platform.openapi.yaml",
    "contracts/commercial-platform.asyncapi.yaml",
    "manifests/capability-catalog.json",
    "manifests/platform-module-index.json",
    "manifests/architecture-layer-index.json",
    "manifests/capability-boundary-index.json",
    "manifests/workspace-index.json",
    "manifests/integration-index.json",
    "manifests/runtime-area-index.json",
    "manifests/deployment-model-index.json",
    "manifests/proposal-management.manifest.json",
]

REQUIRED_CAPABILITIES = {
    "crm",
    "campaign-management",
    "social-publishing",
    "lead-management",
    "contact-management",
    "opportunity-management",
    "proposal-management",
    "calendar-meetings",
    "ai-assistant-panel",
    "analytics",
    "document-management",
}

REQUIRED_PLATFORM_MODULE_IDS = {
    "F01", "F02", "F03", "F04", "F05", "F06",
    "M01", "M02", "M03", "M04", "M05", "M06", "M07", "M08",
    "R01", "R02", "R03", "R04", "R05", "R06", "R07", "R08",
    "C01", "C02", "C03", "C04", "C05", "C06",
    "I01", "I02", "I03", "I04", "I05",
    "P01", "P02", "P03", "P04", "P05", "P06", "P07", "P08", "P09", "P10",
}

REQUIRED_WORKSPACES = [
    "Executive Command Center",
    "Sales Workspace",
    "CRM Workspace",
    "Campaign Workspace",
    "Outreach Workspace",
    "Marketing Workspace",
    "Knowledge Workspace",
    "Partner Workspace",
    "University Workspace",
    "Government Workspace",
    "Operations Workspace",
]

REQUIRED_WORKSPACE_IDS = {
    "executive-command-center",
    "sales-workspace",
    "crm-workspace",
    "campaign-workspace",
    "outreach-workspace",
    "marketing-workspace",
    "knowledge-workspace",
    "partner-workspace",
    "university-workspace",
    "government-workspace",
    "operations-workspace",
}

REQUIRED_INTEGRATIONS = [
    "SETU ERP",
    "Artha",
    "Sampada",
    "Niyantran",
    "Logistics",
    "Email",
    "Calendar",
    "WhatsApp",
    "LinkedIn",
    "Instagram",
    "YouTube",
    "GitHub",
    "Notion",
    "Google Workspace",
    "Microsoft 365",
    "Voice Platform",
    "Knowledge Platform",
]

REQUIRED_INTEGRATION_IDS = {
    "setu",
    "artha",
    "sampada",
    "niyantran",
    "logistics",
    "email",
    "calendar",
    "whatsapp",
    "linkedin",
    "instagram",
    "youtube",
    "github",
    "notion",
    "google-workspace",
    "microsoft-365",
    "voice-platform",
    "knowledge-platform",
}

REQUIRED_RUNTIME_AREA_IDS = {
    "environment-structure",
    "configuration-management",
    "secrets-management",
    "logging",
    "monitoring",
    "audit-trails",
    "health-checks",
    "scaling",
    "tenant-isolation",
    "plugin-loading",
    "module-discovery",
    "runtime-observability",
    "recovery-strategy",
}

REQUIRED_DEPLOYMENTS = [
    "SaaS",
    "Enterprise",
    "Government",
    "On-Premises",
    "Hybrid Cloud",
    "Air-Gapped Environments",
]

REQUIRED_DEPLOYMENT_IDS = {
    "saas",
    "enterprise",
    "government",
    "on-premises",
    "hybrid-cloud",
    "air-gapped",
}


def require(condition: bool, message: str, failures: list[str]) -> None:
    if not condition:
        failures.append(message)


def main() -> int:
    failures: list[str] = []

    for relative in REQUIRED_FILES:
        require((ROOT / relative).is_file(), f"missing required file: {relative}", failures)

    if failures:
        for failure in failures:
            print(f"FAIL: {failure}")
        return 1

    for relative in [
        "contracts/capability-manifest.schema.json",
        "contracts/event-envelope.schema.json",
        "manifests/capability-catalog.json",
        "manifests/platform-module-index.json",
        "manifests/architecture-layer-index.json",
        "manifests/capability-boundary-index.json",
        "manifests/workspace-index.json",
        "manifests/integration-index.json",
        "manifests/runtime-area-index.json",
        "manifests/deployment-model-index.json",
        "manifests/proposal-management.manifest.json",
    ]:
        try:
            json.loads((ROOT / relative).read_text(encoding="utf-8"))
        except Exception as exc:
            failures.append(f"invalid JSON in {relative}: {exc}")

    catalog = json.loads(
        (ROOT / "manifests/capability-catalog.json").read_text(encoding="utf-8")
    )
    capability_ids = {
        item.get("capability_id") for item in catalog.get("capabilities", [])
    }
    require(
        capability_ids == REQUIRED_CAPABILITIES,
        f"capability catalog mismatch: {sorted(capability_ids)}",
        failures,
    )

    module_index = json.loads(
        (ROOT / "manifests/platform-module-index.json").read_text(encoding="utf-8")
    )
    indexed_module_ids = {
        module["id"]
        for domain in module_index.get("domains", [])
        for module in domain.get("modules", [])
    }
    require(
        module_index.get("module_count") == 43,
        "platform module index must declare 43 modules",
        failures,
    )
    require(
        indexed_module_ids == REQUIRED_PLATFORM_MODULE_IDS,
        "platform module index does not match the Phase 1 module inventory",
        failures,
    )

    layer_index = json.loads(
        (ROOT / "manifests/architecture-layer-index.json").read_text(encoding="utf-8")
    )
    required_layer_names = {
        "Frontend",
        "Backend",
        "API Layer",
        "Workflow Engine",
        "Integration Layer",
        "Authentication",
        "Authorization",
        "Notification Layer",
        "Storage",
        "Caching",
        "Audit Logs",
        "Observability",
    }
    indexed_layer_names = {layer["name"] for layer in layer_index.get("layers", [])}
    require(
        layer_index.get("layer_count") == 12,
        "architecture layer index must declare 12 layers",
        failures,
    )
    require(
        indexed_layer_names == required_layer_names,
        "architecture layer index does not match the required Phase 2 layers",
        failures,
    )

    manifest = json.loads(
        (ROOT / "manifests/proposal-management.manifest.json").read_text(
            encoding="utf-8"
        )
    )
    for key in [
        "capability_id",
        "version",
        "platform_contract",
        "deployment_models",
        "owned_data",
        "inputs",
        "outputs",
        "permissions",
        "apis",
        "events",
        "ui",
        "dependencies",
        "extension_points",
        "health",
        "evidence_obligations",
    ]:
        require(key in manifest, f"sample capability manifest missing key: {key}", failures)
    require(
        manifest.get("capability_id") == "proposal-management",
        "sample capability manifest has wrong capability_id",
        failures,
    )

    boundary_index = json.loads(
        (ROOT / "manifests/capability-boundary-index.json").read_text(
            encoding="utf-8"
        )
    )
    indexed_boundary_ids = {
        capability["id"] for capability in boundary_index.get("capabilities", [])
    }
    require(
        boundary_index.get("capability_count") == 11,
        "capability boundary index must declare 11 capabilities",
        failures,
    )
    require(
        indexed_boundary_ids == REQUIRED_CAPABILITIES,
        "capability boundary index does not match required Phase 3 capabilities",
        failures,
    )
    for capability in boundary_index.get("capabilities", []):
        for key in ["inputs", "outputs", "apis", "dependencies", "extension_points"]:
            require(
                bool(capability.get(key)),
                f"capability boundary {capability.get('id')} missing {key}",
                failures,
            )

    workspace_index = json.loads(
        (ROOT / "manifests/workspace-index.json").read_text(encoding="utf-8")
    )
    indexed_workspace_ids = {
        workspace["id"] for workspace in workspace_index.get("workspaces", [])
    }
    require(
        workspace_index.get("workspace_count") == 11,
        "workspace index must declare 11 workspaces",
        failures,
    )
    require(
        indexed_workspace_ids == REQUIRED_WORKSPACE_IDS,
        "workspace index does not match the required Phase 4 workspaces",
        failures,
    )
    for workspace in workspace_index.get("workspaces", []):
        for key in [
            "users",
            "decisions",
            "capabilities",
            "panels",
            "queues",
            "commands",
            "ai_assistance",
            "prohibited_ai_authority",
            "extension_points",
        ]:
            require(
                bool(workspace.get(key)),
                f"workspace {workspace.get('id')} missing {key}",
                failures,
            )

    integration_index = json.loads(
        (ROOT / "manifests/integration-index.json").read_text(encoding="utf-8")
    )
    indexed_integration_ids = {
        integration["id"]
        for integration in integration_index.get("integrations", [])
    }
    require(
        integration_index.get("integration_count") == 17,
        "integration index must declare 17 integrations",
        failures,
    )
    require(
        indexed_integration_ids == REQUIRED_INTEGRATION_IDS,
        "integration index does not match the required Phase 5 integrations",
        failures,
    )
    for integration in integration_index.get("integrations", []):
        for key in [
            "purpose",
            "data_flow",
            "authentication",
            "approval_requirements",
            "failure_handling",
        ]:
            require(
                bool(integration.get(key)),
                f"integration {integration.get('id')} missing {key}",
                failures,
            )

    runtime_area_index = json.loads(
        (ROOT / "manifests/runtime-area-index.json").read_text(encoding="utf-8")
    )
    indexed_runtime_area_ids = {
        area["id"] for area in runtime_area_index.get("runtime_areas", [])
    }
    require(
        runtime_area_index.get("runtime_area_count") == 13,
        "runtime area index must declare 13 runtime areas",
        failures,
    )
    require(
        indexed_runtime_area_ids == REQUIRED_RUNTIME_AREA_IDS,
        "runtime area index does not match the required Phase 6 runtime areas",
        failures,
    )
    for area in runtime_area_index.get("runtime_areas", []):
        for key in ["owner", "purpose", "controls", "failure_behavior", "evidence"]:
            require(
                bool(area.get(key)),
                f"runtime area {area.get('id')} missing {key}",
                failures,
            )

    deployment_model_index = json.loads(
        (ROOT / "manifests/deployment-model-index.json").read_text(encoding="utf-8")
    )
    indexed_deployment_ids = {
        model["id"]
        for model in deployment_model_index.get("deployment_models", [])
    }
    require(
        deployment_model_index.get("deployment_model_count") == 6,
        "deployment model index must declare 6 deployment models",
        failures,
    )
    require(
        indexed_deployment_ids == REQUIRED_DEPLOYMENT_IDS,
        "deployment model index does not match the required Phase 7 models",
        failures,
    )
    for model in deployment_model_index.get("deployment_models", []):
        for key in [
            "advantages",
            "constraints",
            "infrastructure_needs",
            "operator",
            "isolation",
            "connectivity",
            "release_model",
            "recovery_model",
        ]:
            require(
                bool(model.get(key)),
                f"deployment model {model.get('id')} missing {key}",
                failures,
            )

    capability_doc = (ROOT / "docs/03_MODULAR_CAPABILITY_ARCHITECTURE.md").read_text(
        encoding="utf-8"
    )
    for field in [
        "Inputs",
        "Outputs",
        "APIs",
        "Dependencies",
        "Extension points",
        "Attachment behavior",
        "Attachability Acceptance Tests",
        "Capability Interaction Rules",
    ]:
        require(field in capability_doc, f"capability document missing field: {field}", failures)
    for capability_heading in [
        "## 4.1 CRM",
        "## 4.2 Campaign Management",
        "## 4.3 Social Publishing",
        "## 4.4 Lead Management",
        "## 4.5 Contact Management",
        "## 4.6 Opportunity Management",
        "## 4.7 Proposal Management",
        "## 4.8 Calendar and Meetings",
        "## 4.9 AI Assistant Panel",
        "## 4.10 Analytics",
        "## 4.11 Document Management",
    ]:
        require(
            capability_heading in capability_doc,
            f"Phase 3 capability document missing section: {capability_heading}",
            failures,
        )

    phase1_doc = (ROOT / "docs/01_PLATFORM_CAPABILITY_MAP.md").read_text(
        encoding="utf-8"
    )
    found_module_ids = set(
        re.findall(r"^\|\s*([FMRCIP][0-9]{2})\s*\|", phase1_doc, re.MULTILINE)
    )
    require(
        found_module_ids == REQUIRED_PLATFORM_MODULE_IDS,
        "Phase 1 platform module inventory does not contain the expected 43 modules",
        failures,
    )
    for required_dimension in [
        "Purpose",
        "Accountable owner",
        "Primary dependencies",
        "Expected users",
        "AI capabilities consumed",
        "Owns",
        "Key decisions",
        "Outputs/events",
        "KPIs",
        "Boundary rationale",
    ]:
        require(
            required_dimension in phase1_doc,
            f"Phase 1 capability map missing analysis dimension: {required_dimension}",
            failures,
        )

    phase2_doc = (ROOT / "docs/02_OVERALL_SYSTEM_ARCHITECTURE.md").read_text(
        encoding="utf-8"
    )
    for layer_heading in [
        "# 4. Frontend Layer",
        "# 5. Backend Layer",
        "# 6. API Layer",
        "# 7. Workflow Engine",
        "# 8. Integration Layer",
        "# 9. Authentication Layer",
        "# 10. Authorization Layer",
        "# 11. Notification Layer",
        "# 12. Storage Layer",
        "# 13. Caching Layer",
        "# 14. Audit Logs and Evidence Layer",
        "# 15. Observability Layer",
    ]:
        require(
            layer_heading in phase2_doc,
            f"Phase 2 architecture missing layer section: {layer_heading}",
            failures,
        )
    for architecture_dimension in [
        "Purpose",
        "Communication",
        "Failure behavior",
        "Must not own",
        "Consistency model",
        "Cross-Layer Failure Matrix",
        "Trust Zones",
        "SETU and BHIV Communication",
    ]:
        require(
            architecture_dimension in phase2_doc,
            f"Phase 2 architecture missing dimension: {architecture_dimension}",
            failures,
        )

    workspace_doc = (ROOT / "docs/04_WORKSPACE_ARCHITECTURE.md").read_text(
        encoding="utf-8"
    )
    for workspace_heading in [
        "## 4.1 Executive Command Center",
        "## 4.2 Sales Workspace",
        "## 4.3 CRM Workspace",
        "## 4.4 Campaign Workspace",
        "## 4.5 Outreach Workspace",
        "## 4.6 Marketing Workspace",
        "## 4.7 Knowledge Workspace",
        "## 4.8 Partner Workspace",
        "## 4.9 University Workspace",
        "## 4.10 Government Workspace",
        "## 4.11 Operations Workspace",
    ]:
        require(
            workspace_heading in workspace_doc,
            f"Phase 4 workspace document missing section: {workspace_heading}",
            failures,
        )
    for workspace_dimension in [
        "Purpose",
        "Who uses it?",
        "What decisions happen there?",
        "Capabilities and dependencies",
        "Signals and KPIs",
        "Work queues",
        "Panels",
        "Commands",
        "What AI capabilities assist there?",
        "Permissions and approvals",
        "Degraded states",
        "Extension points",
        "Cross-workspace handoff rules",
        "Attachability and acceptance criteria",
    ]:
        require(
            workspace_dimension in workspace_doc,
            f"Phase 4 workspace architecture missing dimension: {workspace_dimension}",
            failures,
        )
    require(
        workspace_doc.count("```text") >= 14,
        "workspace document does not contain the common flows and 11 workspace layouts",
        failures,
    )

    integration_doc = (ROOT / "docs/05_INTEGRATION_ARCHITECTURE.md").read_text(
        encoding="utf-8"
    )
    for integration_heading in [
        "## 4.1 SETU",
        "## 4.2 Artha",
        "## 4.3 Sampada",
        "## 4.4 Niyantran",
        "## 4.5 Logistics",
        "## 4.6 Email",
        "## 4.7 Calendar",
        "## 4.8 WhatsApp",
        "## 4.9 LinkedIn",
        "## 4.10 Instagram",
        "## 4.11 YouTube",
        "## 4.12 GitHub",
        "## 4.13 Notion",
        "## 4.14 Google Workspace",
        "## 4.15 Microsoft 365",
        "## 4.16 Voice Platform",
        "## 4.17 Knowledge Platform",
    ]:
        require(
            integration_heading in integration_doc,
            f"Phase 5 integration document missing section: {integration_heading}",
            failures,
        )
    for field in [
        "**Purpose:**",
        "**Direction of data flow:**",
        "**Authentication:**",
        "**Approval requirements:**",
        "**Failure handling:**",
    ]:
        require(
            integration_doc.count(field) == 17,
            f"Phase 5 must define {field} exactly once for all 17 integrations",
            failures,
        )
    for integration_dimension in [
        "Shared integration contract",
        "Connector account model",
        "Approval classes",
        "Conflict and ownership policy",
        "Outbound action safety",
        "Failure taxonomy and response",
        "Observability and operator controls",
        "Architecture assumptions requiring contract confirmation",
        "Phase 5 acceptance criteria",
    ]:
        require(
            integration_dimension in integration_doc,
            f"Phase 5 integration architecture missing dimension: {integration_dimension}",
            failures,
        )

    runtime_doc = (ROOT / "docs/06_RUNTIME_ARCHITECTURE.md").read_text(
        encoding="utf-8"
    )
    for runtime_heading in [
        "## 4.1 Environment structure",
        "## 4.2 Configuration management",
        "## 4.3 Secrets management",
        "## 4.4 Logging",
        "## 4.5 Monitoring",
        "## 4.6 Audit trails",
        "## 4.7 Health checks",
        "## 4.8 Scaling",
        "## 4.9 Tenant isolation",
        "## 4.10 Plugin loading",
        "## 4.11 Module discovery",
        "## 4.12 Runtime observability",
        "## 4.13 Recovery strategy",
    ]:
        require(
            runtime_heading in runtime_doc,
            f"Phase 6 runtime document missing section: {runtime_heading}",
            failures,
        )
    for runtime_dimension in [
        "Production runtime topology",
        "Required runtime area summary",
        "Purpose",
        "Failure behavior",
        "Release and change operation",
        "Production readiness gate",
        "Phase 6 acceptance criteria",
        "RPO",
        "RTO",
    ]:
        require(
            runtime_dimension in runtime_doc,
            f"Phase 6 production runtime missing dimension: {runtime_dimension}",
            failures,
        )

    deployment_doc = (ROOT / "docs/07_DEPLOYMENT_BLUEPRINT.md").read_text(
        encoding="utf-8"
    )
    for deployment_heading in [
        "## 5.1 SaaS",
        "## 5.2 Enterprise",
        "## 5.3 Government",
        "## 5.4 On-Premises",
        "## 5.5 Hybrid Cloud",
        "## 5.6 Air-Gapped Environments",
    ]:
        require(
            deployment_heading in deployment_doc,
            f"Phase 7 deployment blueprint missing section: {deployment_heading}",
            failures,
        )
    for field in [
        "**Advantages:**",
        "**Constraints:**",
        "**Infrastructure needs:**",
    ]:
        require(
            deployment_doc.count(field) == 6,
            f"Phase 7 must define {field} exactly once for all 6 models",
            failures,
        )
    for deployment_dimension in [
        "Portable deployment contract",
        "Deployment decision model",
        "Shared deployment building blocks",
        "Deployment comparison",
        "Infrastructure sizing inputs",
        "Release distribution by model",
        "Backup and disaster recovery by model",
        "Phase 7 acceptance criteria",
    ]:
        require(
            deployment_dimension in deployment_doc,
            f"Phase 7 deployment blueprint missing dimension: {deployment_dimension}",
            failures,
        )

    main_doc = (ROOT / "COMMERCIAL_PLATFORM_ARCHITECTURE_V1.md").read_text(
        encoding="utf-8"
    )
    require(
        main_doc.count("```text") >= 5,
        "main architecture needs at least 5 clean text diagrams",
        failures,
    )
    for term in [
        "Frontend",
        "Backend",
        "API",
        "Workflow",
        "Integration",
        "Authentication",
        "Authorization",
        "Notification",
        "Storage",
        "Caching",
        "Audit",
        "Observability",
    ]:
        combined = main_doc + (ROOT / "docs/02_OVERALL_SYSTEM_ARCHITECTURE.md").read_text(
            encoding="utf-8"
        )
        require(term.lower() in combined.lower(), f"architecture layer missing: {term}", failures)

    quick_reference = (ROOT / "docs/00_ARCHITECTURE_QUICK_REFERENCE.md").read_text(
        encoding="utf-8"
    )
    require(
        quick_reference.count("```text") >= 7,
        "architecture quick reference needs at least 7 text diagrams",
        failures,
    )
    for summarized_flow in [
        "Commercial lifecycle",
        "Governed command",
        "Integration delivery",
        "Workspace composition",
        "Tenant isolation",
        "Capability lifecycle",
        "Runtime recovery",
        "Deployment profiles"
    ]:
        require(
            summarized_flow in quick_reference,
            f"architecture quick reference missing flow: {summarized_flow}",
            failures,
        )

    diagram_catalog = (
        ROOT / "docs/12_ARCHITECTURE_DIAGRAM_CATALOG.md"
    ).read_text(encoding="utf-8")
    for diagram_category in [
        "# 2. High-Level Architecture Diagrams",
        "# 3. Module Interaction Diagrams",
        "# 4. API Flow Diagrams",
        "# 5. Workspace Wireframes - Low Fidelity",
    ]:
        require(
            diagram_category in diagram_catalog,
            f"architecture diagram catalog missing category: {diagram_category}",
            failures,
        )
    require(
        diagram_catalog.count("```text") >= 22,
        "architecture diagram catalog must contain at least 22 text diagrams",
        failures,
    )
    for workspace_wireframe in [
        "Executive Command Center",
        "Sales Workspace",
        "CRM Workspace",
        "Campaign Workspace",
        "Outreach Workspace",
        "Marketing Workspace",
        "Knowledge Workspace",
        "Partner Workspace",
        "University Workspace",
        "Government Workspace",
        "Operations Workspace",
    ]:
        require(
            workspace_wireframe in diagram_catalog,
            f"diagram catalog missing workspace wireframe: {workspace_wireframe}",
            failures,
        )

    submission_index = (ROOT / "SUBMISSION_INDEX.md").read_text(encoding="utf-8")
    for deliverable in [
        "1 | Platform Capability Map",
        "2 | Overall System Architecture",
        "3 | Modular Capability Architecture",
        "4 | Workspace Architecture",
        "5 | Integration Architecture",
        "6 | Runtime Architecture",
        "7 | Deployment Blueprint",
        "8 | Recommended Technology Stack",
        "9 | Risks & Unknowns",
        "10 | Commercial Platform Architecture v1",
    ]:
        require(
            deliverable in submission_index,
            f"final submission index missing deliverable: {deliverable}",
            failures,
        )
    for required_diagram in [
        "high-level architecture diagrams",
        "module interaction diagrams",
        "API flow diagrams",
        "low-fidelity workspace wireframes",
    ]:
        require(
            required_diagram in submission_index,
            f"final submission index missing diagram category: {required_diagram}",
            failures,
        )

    evaluation_traceability = (
        ROOT / "docs/13_EVALUATION_CRITERIA_TRACEABILITY.md"
    ).read_text(encoding="utf-8")
    for criterion_heading in [
        "## 3. Platform thinking",
        "## 4. Modular architecture",
        "## 5. Integration readiness",
        "## 6. Scalability",
        "## 7. Production readiness",
        "## 8. SETU compatibility",
        "## 9. BHIV ecosystem alignment",
        "## 10. Extensibility",
    ]:
        require(
            criterion_heading in evaluation_traceability,
            f"evaluation traceability missing criterion: {criterion_heading}",
            failures,
        )
    require(
        evaluation_traceability.count("**Acceptance test:**") == 8,
        "each of the 8 evaluation criteria must define an acceptance test",
        failures,
    )
    for traceability_dimension in [
        "Evaluation summary",
        "Reviewer proof points",
        "Known limitation",
        "Evaluation risks and mitigations",
        "Recommended evaluator reading path",
    ]:
        require(
            traceability_dimension in evaluation_traceability,
            f"evaluation traceability missing dimension: {traceability_dimension}",
            failures,
        )

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for link in re.findall(r"\[[^\]]+\]\(([^)]+)\)", readme):
        if "://" not in link and not link.startswith("#"):
            require((ROOT / link).exists(), f"broken README link: {link}", failures)

    for yaml_name in [
        "contracts/commercial-platform.openapi.yaml",
        "contracts/commercial-platform.asyncapi.yaml",
    ]:
        text = (ROOT / yaml_name).read_text(encoding="utf-8")
        require("\t" not in text, f"tab indentation in YAML: {yaml_name}", failures)
        require("version: 1.0.0" in text, f"missing contract version in {yaml_name}", failures)

    if failures:
        for failure in failures:
            print(f"FAIL: {failure}")
        return 1

    print(
        "OK: assignment package verified "
        f"({len(REQUIRED_PLATFORM_MODULE_IDS)} Phase 1 modules, "
        f"{len(required_layer_names)} Phase 2 layers, "
        f"{len(REQUIRED_CAPABILITIES)} Phase 3 capabilities, "
        f"{len(REQUIRED_WORKSPACES)} workspaces, "
        f"{len(REQUIRED_INTEGRATIONS)} integrations, "
        f"{len(REQUIRED_RUNTIME_AREA_IDS)} runtime areas, "
        f"{len(REQUIRED_DEPLOYMENTS)} deployment models)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
