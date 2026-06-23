# 11. Source Alignment

## Repositories reviewed

The architecture uses patterns from the supplied repositories without treating their
existing code as the new commercial domain implementation.

| Repository | Reviewed commit | Reused pattern |
|---|---|---|
| Runtime-Operations-And-Production-Readiness | `dd2cceb75542d65809a984d771c6c9b85ad78975` | durable queue/workers, lifecycle, behavioral dependency probes, heartbeat, recovery, operational evidence |
| Constitutional-Runtime-Convergence-Sprint | `51c24b844295ef2d81a3c57434ec58dc53d625e7` | fail-closed contract convergence, ownership boundaries, replay and lineage validation, independent readiness |
| SHAKTI-TANTRA-Operationalization-Sprint | `a628566d9bacf8b123015f000132d640ec38b74e` | runtime gateway, adapter boundaries, status transitions, trace continuity, compatibility-first integration |
| tantra-evidence-integration | `800c04d439f571a61eb7f462a404cf72eec52c7c` | evidence/lineage/replay/handover bundles, deterministic identifiers, artifact hashing, consumer validation |
| Runtime-Evidence-Producer | `00758e92b5145bc17ca7b38538fa944f01cb0beb` | self-contained evidence packages, input normalization, replay reconstruction, failure taxonomy |
| Shakti-GC-Infra (local canonical clone) | local workspace clone | append-only governance, authority ceilings, consumer/action registries, deterministic replay |
| Parikshak-system (local canonical clone) | local workspace clone | human approval boundary, frozen contracts, readiness checks, event journal, startup safety gate |

All five supplied GitHub clones were fetched and verified to match their current
`origin/main` on June 22, 2026.

## Patterns intentionally carried forward

### Authority separation

The commercial platform orchestrates; it does not silently absorb the authority of
Identity, Governance, Evidence, Replay, Knowledge, SETU, or readiness certification.

### Fail-closed consumption

Consumers reject:

- missing trace/tenant/contract identifiers;
- unsupported versions;
- missing approval or authority;
- broken artifact hashes;
- missing replay or lineage for governed actions;
- unregistered capability or connector identities.

### Evidence chain

Important commercial actions produce linked:

- action/evidence record;
- lineage reference;
- replay/workflow reference;
- approval/governance receipt;
- provider or storage receipt;
- handover/index metadata.

### Durable runtime

The commercial runtime adopts:

- persistent intake before acknowledgement;
- bounded worker pools;
- behavioral dependency health;
- checkpoints and restart recovery;
- versioned contracts;
- heartbeat and freshness;
- failure simulations and proof artifacts.

### Human authority

AI and automation may prepare, classify, route, or recommend. Policy-defined releases,
approvals, publications, financial commitments, exports, and irreversible actions remain
human-controlled where required.

## Patterns not copied directly

- SQLite is not the recommended multi-tenant production database for CIOP. PostgreSQL is
  the baseline; SQLite remains suitable for local/offline utilities and narrow edge use.
- The seven-phase Mitra runtime is not imposed on every commercial request. Its trust
  pattern is used selectively for governed actions.
- Existing SHAKTI/TANTRA evidence schemas remain external compatibility references.
  CIOP uses adapters rather than redefining those authorities.
- Existing repository domain names and task-review workflows are not commercial CRM
  domain models.

## External standards referenced

- OpenAPI for HTTP contracts
- AsyncAPI for event contracts
- CloudEvents for event envelope interoperability
- W3C Trace Context for distributed tracing
- OpenTelemetry for telemetry
- OIDC/OAuth for identity and authorization delegation
- PostgreSQL row-level policies for defense-in-depth tenant filtering
- OpenFeature for provider-neutral feature flags

