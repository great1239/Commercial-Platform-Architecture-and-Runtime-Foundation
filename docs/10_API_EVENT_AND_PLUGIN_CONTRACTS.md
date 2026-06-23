# 10. API, Event, and Plugin Contracts

## API conventions

### Required headers

| Header | Requirement |
|---|---|
| `Authorization` | bearer token or workload identity |
| `traceparent` | W3C trace context |
| `X-Tenant-ID` | required and matched to authorized token context |
| `Idempotency-Key` | required for externally initiated mutation commands |
| `X-Contract-Version` | caller contract version |
| `If-Match` | required for version-sensitive updates |

### Response conventions

- `200/201`: completed;
- `202`: durable workflow accepted or awaiting approval;
- `400`: malformed command;
- `401`: unauthenticated;
- `403`: unauthorized or policy rejected;
- `404`: not visible in tenant/authorization scope;
- `409`: version, state, duplicate, or idempotency conflict;
- `422`: semantically invalid command;
- `429`: quota/rate limit;
- `503`: capability/dependency unavailable with retry guidance.

Errors use:

```json
{
  "error": {
    "code": "APPROVAL_REQUIRED",
    "message": "Proposal send requires finance approval.",
    "trace_id": "trace_...",
    "retryable": false,
    "details": {
      "workflow_id": "wf_...",
      "approval_id": "approval_..."
    }
  }
}
```

## Command envelope

```json
{
  "command_id": "cmd_...",
  "command_type": "proposal.send.v1",
  "tenant_id": "tenant_...",
  "actor": {
    "id": "user_...",
    "type": "human",
    "roles": ["account_executive"]
  },
  "occurred_at": "2026-06-22T12:00:00Z",
  "contract_version": "1.0.0",
  "schema_version": "1.0.0",
  "idempotency_key": "tenant-proposal-send-123",
  "correlation_id": "corr_...",
  "causation_id": "cmd_parent_...",
  "data": {
    "proposal_id": "proposal_...",
    "version": 4
  }
}
```

## Event envelope

The event schema extends CloudEvents-compatible attributes with tenant and lineage data:

```json
{
  "specversion": "1.0",
  "id": "evt_...",
  "source": "ciop://proposal-management",
  "type": "com.ciop.proposal.sent.v1",
  "subject": "proposal/proposal_123",
  "time": "2026-06-22T12:00:02Z",
  "datacontenttype": "application/json",
  "dataschema": "https://contracts.ciop.local/events/proposal-sent/1.0.0",
  "tenantid": "tenant_...",
  "traceid": "trace_...",
  "correlationid": "corr_...",
  "causationid": "cmd_...",
  "contractversion": "1.0.0",
  "partitionkey": "proposal_123",
  "data": {
    "proposal_id": "proposal_123",
    "opportunity_id": "opportunity_42",
    "document_version": 4,
    "provider_receipt_id": "mail_..."
  }
}
```

Event rules:

- past events are immutable;
- consumers ignore unknown optional fields;
- breaking payload changes create a new event major/versioned type;
- producers retain the old event during an agreed migration window;
- sensitive data is referenced rather than copied unless required;
- event consumers are idempotent by event ID;
- ordering is guaranteed only within the documented partition key.

## Workflow status contract

```json
{
  "workflow_id": "wf_...",
  "workflow_type": "proposal-send",
  "tenant_id": "tenant_...",
  "state": "AWAITING_APPROVAL",
  "current_step": "finance-approval",
  "started_at": "2026-06-22T12:00:00Z",
  "updated_at": "2026-06-22T12:00:01Z",
  "approval": {
    "approval_id": "approval_...",
    "required_roles": ["finance_approver"],
    "expires_at": "2026-06-24T12:00:00Z"
  },
  "links": {
    "self": "/api/v1/workflows/wf_...",
    "evidence": "/api/v1/evidence/trace_..."
  }
}
```

## Capability manifest

Minimum shape:

```json
{
  "capability_id": "proposal-management",
  "name": "Proposal Management",
  "version": "1.0.0",
  "publisher": "ciop.first-party",
  "platform_contract": ">=1.0.0 <2.0.0",
  "deployment_models": ["embedded", "remote-service"],
  "permissions": ["proposal.read", "proposal.write", "proposal.send"],
  "approval_actions": ["proposal.send", "proposal.discount.override"],
  "apis": [{"name": "proposal-api", "spec": "contracts/proposal.openapi.yaml"}],
  "events": {
    "publishes": ["com.ciop.proposal.sent.v1"],
    "consumes": ["com.ciop.opportunity.stage_changed.v1"]
  },
  "ui": {
    "routes": ["/sales/proposals"],
    "slots": ["sales.workspace.main", "opportunity.detail.documents"]
  },
  "dependencies": [
    {"capability_id": "document-management", "version": ">=1.0.0 <2.0.0"}
  ],
  "health": {
    "liveness": "/live",
    "readiness": "/ready"
  },
  "evidence_obligations": ["proposal.send", "proposal.approve"]
}
```

## Plugin authority rules

- A manifest requests scopes; it does not grant them.
- Tenant enablement cannot exceed platform administrator approval.
- Runtime tokens contain only granted scopes.
- Plugins cannot register hidden routes, events, cron jobs, tools, or data stores.
- UI extensions receive a constrained SDK and scoped record projections.
- Remote capabilities use workload identity and mTLS.
- Sandboxed transforms have CPU, memory, time, network, and filesystem limits.
- Plugin changes are audited and reversible.

## Compatibility

| Change | Compatibility |
|---|---|
| add optional response/event field | backward-compatible minor |
| add new endpoint/event type | backward-compatible minor |
| add required request field | breaking major |
| remove/rename field | breaking major |
| change meaning/unit | breaking major |
| widen accepted enum | usually minor; consumers must ignore unknowns |
| narrow accepted enum | breaking |
| change approval requirement | policy change; may require governance review even if schema-compatible |

