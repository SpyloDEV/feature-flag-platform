# Feature Flag Platform

[![CI](https://github.com/SpyloDEV/feature-flag-platform/actions/workflows/ci.yml/badge.svg)](https://github.com/SpyloDEV/feature-flag-platform/actions/workflows/ci.yml)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688)
![Next.js](https://img.shields.io/badge/Next.js-15-black)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1)
![Redis](https://img.shields.io/badge/Redis-7-DC382D)
![TypeScript](https://img.shields.io/badge/TypeScript-strict-3178C6)

A lead-level feature flag and experimentation platform for engineering and product teams. It models the core ideas behind LaunchDarkly or Statsig: projects, environments, flags, targeting rules, segments, deterministic percentage rollouts, API-key protected evaluation, SDK examples, audit logs, and rollout analytics.

This is built as a real internal platform project rather than a CRUD demo. The backend has service/repository layers, policy checks, API key hashing, PostgreSQL migrations, and tests. The frontend is a polished enterprise dashboard for flag operations.

## Architecture

```mermaid
flowchart LR
  UI["Next.js Dashboard"] --> API["FastAPI API"]
  SDK["SDK / Server App"] --> Eval["POST /evaluate"]
  Eval --> Auth["API Key Auth"]
  Auth --> Engine["Evaluation Engine"]
  Engine --> DB[(PostgreSQL)]
  Engine --> Redis[(Redis Cache/Broker)]
  API --> DB
  API --> Audit["Audit Trail"]
  API --> Analytics["Usage Analytics"]
```

## Core Features

- JWT authentication with register, login, and current user endpoint
- Organizations, projects, project members, and roles: owner, admin, developer, viewer
- Development, staging, and production environments per project
- Feature flag CRUD with boolean, string, number, and JSON flags
- Rule engine with all users, user targeting, segment targeting, attribute matching, percentage rollout, and kill switch rules
- Deterministic percentage rollout based on `user_id + flag_key`
- Reusable user segments with attribute conditions
- API-key protected `/evaluate` and `/batch-evaluate`
- Evaluation event storage for analytics and rollout health
- Hashed API keys with environment scoping and revoke flow
- Audit logs for flag, rule, segment, environment, rollout, and API key changes
- Docker Compose with backend, frontend, PostgreSQL, and Redis
- GitHub Actions CI for backend lint/tests and frontend lint/typecheck/build

## Evaluation Flow

1. SDK sends `POST /api/v1/evaluate` with an API key.
2. API key is hashed and matched against active credentials.
3. Environment scope is validated.
4. Flag config is loaded by project and flag key.
5. Active rules are evaluated by priority.
6. Percentage rollouts use a stable SHA-256 bucket.
7. The decision is returned and stored as an evaluation event.

```json
{
  "flag_key": "new_dashboard",
  "enabled": true,
  "value": true,
  "reason": "percentage_rollout",
  "variant": "enabled",
  "latency_ms": 4
}
```

## API Examples

```bash
curl -X POST http://localhost:8000/api/v1/evaluate \
  -H "Content-Type: application/json" \
  -H "X-API-Key: sk_live_demo_feature_flag_key" \
  -d '{
    "flag_key": "new_dashboard",
    "environment_key": "production",
    "user": {
      "id": "user_123",
      "email": "ada@example.com",
      "country": "DE",
      "plan": "pro",
      "custom": { "company_size": "startup" }
    },
    "default_value": false
  }'
```

Create a percentage rollout rule:

```json
{
  "environment_id": "env_123",
  "rule_type": "percentage_rollout",
  "rollout_percentage": 35,
  "enabled_value": true,
  "priority": 20
}
```

## SDK Examples

Python:

```python
from feature_flags import FeatureFlagClient

client = FeatureFlagClient(
    api_url="http://localhost:8000/api/v1",
    api_key="sk_live_demo_feature_flag_key",
)

enabled = client.evaluate(
    "new_dashboard",
    "production",
    {"id": "user_123", "email": "ada@example.com", "country": "DE"},
    default_value=False,
)
```

JavaScript example lives in `sdk/javascript/example.ts`.

## Local Setup

```bash
cp .env.example .env
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
alembic upgrade head
uvicorn app.main:app --reload
```

In another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open:

- Frontend: `http://localhost:3000`
- API docs: `http://localhost:8000/docs`

## Docker Setup

```bash
cp .env.example .env
docker compose up --build
```

Services:

- Backend API: `http://localhost:8000`
- Frontend: `http://localhost:3000`
- PostgreSQL: `localhost:5432`
- Redis: `localhost:6379`

## Tests

```bash
make lint
make test
```

Backend-only:

```bash
cd backend
ruff check .
black --check .
pytest
```

Frontend-only:

```bash
cd frontend
npm run lint
npm run typecheck
npm run build
```

## Demo Data

```bash
cd backend
python scripts/seed_demo.py
```

Demo credentials:

- Email: `platform@example.com`
- Password: `SecurePass123!`
- API key: `sk_live_demo_feature_flag_key`

Seeded objects include:

- Organization: SpyloDEV Product Engineering
- Project: Growth Platform
- Environments: development, staging, production
- Flags: `new_dashboard`, `ai_summary`, `checkout_v2`, `beta_invites`
- Segments: `beta_users`, `germany_users`, `pro_plan_users`
- Rules, evaluation events, API key, and audit logs

## Folder Structure

```text
backend/
  app/
    api/routes/
    core/
    db/
    models/
    repositories/
    schemas/
    services/
    workers/
  alembic/
  tests/
frontend/
  app/
  components/
  hooks/
  lib/
  types/
sdk/
  python/
  javascript/
```

## Why This Is Lead-Level

This project demonstrates platform and product engineering patterns that matter in real SaaS systems: stable evaluation semantics, environment-scoped API keys, deterministic rollouts, policy guardrails, auditability, clean API design, migrations, CI, Dockerized local development, and a dashboard built for operators rather than a tutorial landing page.

<!-- lead-level-notes:start -->

## Lead-Level Architecture Notes

### Problem

Feature releases become risky when flags, targeting rules, environments, rollout percentages, experiments, and audit history live in code or scattered config. Teams need deterministic evaluation and safe production controls.

### Solution

The platform models organizations, projects, environments, flags, rules, segments, variants, API keys, evaluations, analytics, policies, and audit logs. The evaluation API is API-key protected and deterministic, while the dashboard gives product and engineering teams rollout visibility.

### Architecture Overview

This is a portfolio/simulation project, but it is structured around the same boundaries a production team would care about:

- Frontend/client: Next.js frontend.
- Backend API: FastAPI routes stay thin and delegate business rules to services.
- Database: PostgreSQL is the source of truth for relational state, ownership, and auditability.
- Redis: Used where the project needs queues, Pub/Sub, cache-ready paths, or rate-limit-ready primitives.
- Background jobs: Evaluation is synchronous, but analytics aggregation can move to workers as event volume grows.
- Integrations: Mock providers are kept behind service boundaries so real vendors can be added without changing API contracts.
- Runtime flow: Requests validate identity and tenant access first, then call services that persist state, emit logs, and enqueue async work when needed.

Key components:

- Next.js flag management dashboard
- FastAPI evaluation and admin API
- PostgreSQL for flags, rules, segments, keys, evaluations, and audit logs
- Redis for cache/rate-limit-ready paths
- SDK examples for Python and JavaScript
- Policy service for production rollout guardrails

### Mermaid Diagrams

#### System Overview

```mermaid
flowchart LR
  Frontend[Next.js dashboard] --> API[FastAPI backend]
  SDK[SDKs or integrations] --> API
  API --> DB[(PostgreSQL)]
  API --> Redis[(Redis)]
  API --> Logs[Audit and execution logs]
  Redis --> Async[Workers or realtime consumers]
  Async --> DB
  API --> Mock[Mock external integrations]
```

#### Flag Evaluation Flow

```mermaid
sequenceDiagram
  participant SDK
  participant API
  participant Cache as Redis/cache-ready layer
  participant DB as PostgreSQL
  participant Evaluator
  SDK->>API: POST /evaluate
  API->>DB: Verify hashed API key and environment scope
  API->>Cache: Read cached flag config when available
  API->>Evaluator: Evaluate rules by priority
  Evaluator->>Evaluator: Hash user_id and flag_key for rollout
  API->>DB: Store evaluation event
  API->>SDK: Return value, variant, and reason
```

### Lead-Level Engineering Decisions

- FastAPI keeps the API surface explicit, typed, and easy to document through OpenAPI.
- PostgreSQL is used for durable relational state because the core domain depends on ownership, filtering, constraints, and audit history.
- Service and repository layers keep route handlers small and make permission checks, workflows, and business rules easier to test.
- Redis is used for lightweight async coordination, Pub/Sub, cache-ready access patterns, or rate limiting depending on the product shape.
- Pydantic schemas define clear input/output contracts and avoid leaking ORM details into HTTP responses.
- Docker Compose keeps the local runtime close to a real deployment without hiding the moving parts.
- The project would need Kafka or another event stream when message volume, replay, ordering, or cross-service consumers outgrow Redis queues or Pub/Sub.
- Kubernetes would make sense once multiple API/worker replicas, autoscaling, secrets management, and rollout strategy become operational concerns.
- Object storage becomes necessary when user-uploaded files, exports, or artifacts should not live on local disk.

### Production Considerations

- Rate limiting should be applied to authentication, public ingestion, webhook, and API-key protected endpoints.
- Important POST endpoints should support idempotency keys when clients may retry after timeouts.
- Workers should record retry attempts, terminal failures, and enough context for support/debugging.
- Structured logging should include request IDs, actor IDs, tenant/workspace IDs, and resource IDs where safe.
- Health checks should distinguish process health from dependency readiness for database, Redis, and workers.
- Error responses should stay consistent and avoid leaking internal exception details.
- Pagination and filtering should be mandatory for list endpoints that can grow with customer usage.
- Validation should happen at the API boundary and again inside domain services for sensitive state transitions.
- Audit logs should be append-only from the application's point of view and easy to filter by actor/action/resource.

### Security Considerations

- JWT secrets and database credentials belong in environment variables or a secret manager, never in source code.
- Passwords should be hashed with a slow password hashing algorithm and never logged.
- API keys should be shown only once, stored hashed, scoped to the smallest useful surface, and revocable.
- RBAC or workspace membership checks should happen before returning or mutating tenant-owned resources.
- Tenant/workspace isolation should be tested with explicit cross-tenant access attempts.
- Input validation should cover request bodies, path parameters, uploaded files, and integration payloads.
- Safe defaults matter: deny by default, keep production actions stricter, and prefer explicit allow lists.
- The most important security boundary in this project is hashed API keys, project/environment scoping, and production rollout policy checks.

### Observability

- Request logs should capture method, path, status, latency, and correlation ID.
- Domain logs should capture state transitions such as queued, processing, completed, failed, revoked, or retried.
- Audit logs explain who changed what and when.
- Metrics/analytics endpoints provide a product-facing view of usage, failure rates, and operational health.
- `/health` gives a basic load balancer check; production would add dependency checks and build/version metadata.
- Error tracking can be mocked locally, but production should send exceptions to Sentry or a similar system.
- Realtime log streams, where present, are for operator feedback and should not replace persisted logs.

### Scaling Strategy

- MVP: one API instance, one PostgreSQL database, one Redis instance, and one worker process is enough to validate the product shape.
- Next step: run multiple API replicas, separate worker queues by workload, and add indexes for tenant ID, status, timestamps, and foreign keys.
- Caching: cache read-heavy reference data carefully and keep invalidation tied to writes or versioned configs.
- Queues: keep short jobs on Redis; move to Kafka, Redpanda, or a managed queue when replay, ordering, or long retention are needed.
- Database: use connection pooling, query plans, and read replicas before introducing unnecessary data stores.
- Horizontal scaling should preserve tenant isolation, idempotency, and clear ownership of background jobs.
- This system would most likely need a stronger event backbone when high-volume SDK evaluation traffic.

### Future Improvements

- Add edge cache or local SDK config polling
- Add exposure event ingestion for experiments
- Move analytics events to Kafka at high volume
- Kubernetes manifests or Helm charts once runtime topology matters.
- OpenTelemetry traces across API, workers, database calls, and external integrations.
- Sentry or another error tracker for production exception triage.
- Prometheus and Grafana dashboards for latency, queue depth, throughput, and failure rates.
- More contract and integration tests around permission boundaries and failure paths.

<!-- lead-level-notes:end -->
