# Core platform contracts

Define stable interfaces for these concepts before adding many integrations.

- **Model:** provider/model identity, capabilities, request options, streaming, usage, normalized errors.
- **Agent:** immutable version, framework adapter, configuration, allowed tools, knowledge access, memory policy, execution limits.
- **Tool:** stable ID, version, input/output schema, permissions, timeout, execution adapter.
- **Workflow:** versioned directed graph, typed nodes/edges, run state, retries, approvals, events.
- **Knowledge:** source owner, ingestion state, provenance, access policy, document versions, indexed chunks.
- **Execution:** unique ID, tenant and initiator context, type, status, timestamps, references, usage, trace ID, structured errors.

Suggested lifecycle: `queued → running → waiting_input / waiting_approval → completed / failed / cancelled / timed_out`.
