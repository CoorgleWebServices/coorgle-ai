# First milestone: usable workspace foundation

## User outcome

A user can create an account, enter an organisation and workspace, configure an available service, complete a persistent conversation or task, and see useful history and status. Tenant data remains isolated and credentials remain protected.

## Scope

1. Browser authentication and secure session handling.
2. Organisations, workspaces, membership, and backend-enforced roles.
3. Provider/integration registry and secure credential storage.
4. Provider-neutral service gateway and capability selection.
5. Persistent conversations and task records.
6. Streaming interaction and clear progress/error states.
7. Basic workspace UI and navigation.
8. Usage, request, and execution logging.
9. Local development with Docker Compose.
10. CI, migrations, and deployment documentation.

## Acceptance criteria

- Users cannot access another tenant's resources by changing an ID or request parameter.
- Credentials never appear in browser storage, API responses, or logs.
- Interactive requests support progress, cancellation where applicable, and actionable error states.
- Conversation/task history survives API restarts.
- Requests record relevant provider/capability, latency, usage when available, and outcome.
- Tests cover access boundaries, core interaction behaviour, and failure handling.
- A new contributor can run the documented local setup and applicable checks.

## Out of scope for this milestone

Visual workflow editing, complex orchestration, a public extension marketplace, arbitrary code execution, enterprise SSO, and Kubernetes.

This milestone is complete only when all acceptance criteria are verified end to end.
