# Architecture

The host calls the library entry for each authorized turn. Case files own questions and relations. Reply snapshots own delivery content. Reviews link claims to evidence. Learning records hold method decisions. The workspace catalog derives search results and repair queues. See [archive contracts](library.md).

The host agent owns reasoning and report synthesis. PraxTrace owns explicit records, reference checks, snapshots and reusable tools. Hosts supply code, deployment, configuration, read-only data and document access. Credentials and private data remain outside this package.

Flow: question -> scoped source preflight -> revisable analysis brief -> evidence collection -> deterministic checks plus agent semantic review -> versioned delivery -> explicit revalidation.

Implemented modules: library, execution_record, case_records/case_ops/case_search, evidence_review, citation_check, source_inventory, route_map, rule_lookup, compare_periods, product_upstream and upstream_usage. Modules use package-relative imports; no host checkout is imported.

Evidence, claims, freshness and approval are separate concepts. Current records support citations, hashes and explicit review status. A general source registry, automated health checks and dependency-driven claim invalidation are planned, not implemented. The package is a toolkit, not a general agent runtime or a database permission boundary.

## Planned learning and execution extensions

Extend existing case, execution, source, learning and reuse records. A reusable method should declare its version, applicability and exclusions, required inputs, evidence requirements, gap handling, stop conditions and validation scope. Configurable checks should declare object grain, keys, host field mappings and scope, then return execution status, input fingerprints and exceptions. These contracts require implementation and backward-compatible readers.

The host supplies identity mappings, authorized source access and deployment context. Real business records stay in the host. The agent interprets the question, reviews semantic support and writes recommendations. Planned services prepare scoped inputs, recall applicable methods, run deterministic checks and track use and evaluation. Source changes request review of recorded dependencies.

The execution entry should preserve timing boundaries, task intent and immutable revisions across retries and recovery. Semantic review must compare the original request with task intent and recommendations; structural success alone cannot establish that match. The planned recall path should distinguish a recorded candidate, validation, adoption and measured benefit. Priorities and acceptance remain in the roadmap.
