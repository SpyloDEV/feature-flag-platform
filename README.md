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
