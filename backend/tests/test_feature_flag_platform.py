from httpx import AsyncClient

from tests.conftest import create_organization, create_project


async def _project_with_environment(
    client: AsyncClient,
    headers: dict[str, str],
) -> tuple[dict, dict]:
    organization = await create_organization(client, headers)
    project = await create_project(client, headers, organization["id"])
    environments = await client.get(
        f"/api/v1/projects/{project['id']}/environments",
        headers=headers,
    )
    assert environments.status_code == 200, environments.text
    production = next(
        item for item in environments.json() if item["key"] == "production"
    )
    return project, production


async def _create_flag(
    client: AsyncClient,
    headers: dict[str, str],
    project_id: str,
    key: str = "new_dashboard",
) -> dict:
    response = await client.post(
        "/api/v1/flags",
        headers=headers,
        json={
            "project_id": project_id,
            "key": key,
            "name": key.replace("_", " ").title(),
            "description": "Progressive release for dashboard UX.",
            "flag_type": "boolean",
            "default_value": False,
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


async def _create_api_key(
    client: AsyncClient,
    headers: dict[str, str],
    project_id: str,
    environment_id: str,
) -> str:
    response = await client.post(
        "/api/v1/api-keys",
        headers=headers,
        json={
            "project_id": project_id,
            "environment_id": environment_id,
            "name": "Production SDK",
            "scopes": ["evaluate"],
        },
    )
    assert response.status_code == 201, response.text
    return response.json()["secret"]


async def test_project_flag_and_duplicate_key_validation(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    project, _ = await _project_with_environment(client, auth_headers)
    flag = await _create_flag(client, auth_headers, project["id"])

    duplicate = await client.post(
        "/api/v1/flags",
        headers=auth_headers,
        json={
            "project_id": project["id"],
            "key": flag["key"],
            "name": "Duplicate Dashboard",
            "flag_type": "boolean",
            "default_value": False,
        },
    )

    assert duplicate.status_code == 409


async def test_segment_matching_and_evaluation_endpoint(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    project, production = await _project_with_environment(client, auth_headers)
    flag = await _create_flag(client, auth_headers, project["id"])
    segment = await client.post(
        "/api/v1/segments",
        headers=auth_headers,
        json={
            "project_id": project["id"],
            "key": "germany_users",
            "name": "Germany Users",
            "conditions": {
                "all": [{"attribute": "country", "operator": "equals", "value": "DE"}]
            },
        },
    )
    assert segment.status_code == 201, segment.text
    rule = await client.post(
        f"/api/v1/flags/{flag['id']}/rules",
        headers=auth_headers,
        json={
            "environment_id": production["id"],
            "segment_id": segment.json()["id"],
            "rule_type": "segment_targeting",
            "enabled_value": True,
            "priority": 10,
        },
    )
    assert rule.status_code == 201, rule.text
    secret = await _create_api_key(
        client, auth_headers, project["id"], production["id"]
    )

    response = await client.post(
        "/api/v1/evaluate",
        headers={"X-API-Key": secret},
        json={
            "flag_key": "new_dashboard",
            "environment_key": "production",
            "user": {
                "id": "user_123",
                "email": "ada@example.com",
                "country": "DE",
                "plan": "pro",
                "custom": {"company_size": "startup"},
            },
        },
    )

    assert response.status_code == 200, response.text
    assert response.json()["enabled"] is True
    assert response.json()["reason"] == "segment_targeting"


async def test_percentage_rollout_is_deterministic(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    project, production = await _project_with_environment(client, auth_headers)
    flag = await _create_flag(client, auth_headers, project["id"], key="checkout_v2")
    rule = await client.post(
        f"/api/v1/flags/{flag['id']}/rules",
        headers=auth_headers,
        json={
            "environment_id": production["id"],
            "rule_type": "percentage_rollout",
            "rollout_percentage": 35,
            "enabled_value": True,
            "priority": 20,
        },
    )
    assert rule.status_code == 201, rule.text
    secret = await _create_api_key(
        client, auth_headers, project["id"], production["id"]
    )
    payload = {
        "flag_key": "checkout_v2",
        "environment_key": "production",
        "user": {"id": "stable_user", "email": "stable@example.com"},
    }

    first = await client.post(
        "/api/v1/evaluate", headers={"X-API-Key": secret}, json=payload
    )
    second = await client.post(
        "/api/v1/evaluate", headers={"X-API-Key": secret}, json=payload
    )

    assert first.status_code == 200, first.text
    assert second.status_code == 200, second.text
    assert first.json()["enabled"] == second.json()["enabled"]
    assert first.json()["reason"] == second.json()["reason"]


async def test_batch_evaluation_and_analytics(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    project, production = await _project_with_environment(client, auth_headers)
    await _create_flag(client, auth_headers, project["id"], key="ai_summary")
    await _create_flag(client, auth_headers, project["id"], key="beta_invites")
    secret = await _create_api_key(
        client, auth_headers, project["id"], production["id"]
    )

    batch = await client.post(
        "/api/v1/batch-evaluate",
        headers={"X-API-Key": secret},
        json={
            "environment_key": "production",
            "flag_keys": ["ai_summary", "beta_invites"],
            "user": {"id": "user_456", "email": "marie@example.com"},
        },
    )
    analytics = await client.get(
        "/api/v1/analytics/overview",
        headers=auth_headers,
        params={"project_id": project["id"]},
    )

    assert batch.status_code == 200, batch.text
    assert len(batch.json()["results"]) == 2
    assert analytics.status_code == 200, analytics.text
    assert analytics.json()["total_evaluations"] == 2


async def test_archive_and_audit_logs(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    project, _ = await _project_with_environment(client, auth_headers)
    flag = await _create_flag(client, auth_headers, project["id"], key="old_checkout")

    archived = await client.post(
        f"/api/v1/flags/{flag['id']}/archive",
        headers=auth_headers,
    )
    logs = await client.get(
        "/api/v1/audit-logs",
        headers=auth_headers,
        params={"project_id": project["id"]},
    )

    assert archived.status_code == 200, archived.text
    assert archived.json()["status"] == "archived"
    assert logs.status_code == 200, logs.text
    assert any(item["action"] == "flag_archived" for item in logs.json())
