# First milestone: working AI workspace

## User outcome

A user signs in, creates an organisation and workspace, configures a model provider, and has a streamed conversation. History persists, usage is recorded, and tenant data remains isolated.

## Scope

1. Authentication
2. Organisations and workspaces
3. Backend-enforced membership and roles
4. Provider registry and secure credentials
5. Provider-neutral model gateway
6. Streaming chat
7. Conversation persistence
8. Basic chat UI and model selection
9. Usage and request logging
10. Local Docker Compose environment

## Acceptance criteria

- Users cannot access another tenant's conversations by changing an ID.
- Provider credentials never appear in API responses or logs.
- Chat streams to the browser and history survives API restarts.
- Model requests record provider/model, latency, usage when available, and outcome.
- Tests cover access boundaries and core chat behaviour.

Out of scope for this milestone: visual workflow builder, multi-agent orchestration, public marketplace, arbitrary plugin execution, enterprise SSO, and Kubernetes.
