from __future__ import annotations

from dataclasses import dataclass
from typing import Any
from urllib import request
import json


@dataclass(slots=True)
class FeatureFlagClient:
    api_url: str
    api_key: str
    timeout_seconds: int = 3

    def evaluate(
        self,
        flag_key: str,
        environment_key: str,
        user: dict[str, Any],
        default_value: Any = False,
    ) -> Any:
        payload = json.dumps(
            {
                "flag_key": flag_key,
                "environment_key": environment_key,
                "user": user,
                "default_value": default_value,
            }
        ).encode()
        http_request = request.Request(
            f"{self.api_url.rstrip('/')}/evaluate",
            data=payload,
            headers={
                "Content-Type": "application/json",
                "X-API-Key": self.api_key,
            },
            method="POST",
        )
        try:
            with request.urlopen(http_request, timeout=self.timeout_seconds) as response:
                result = json.loads(response.read().decode())
                return result.get("value", default_value)
        except Exception:
            return default_value


if __name__ == "__main__":
    client = FeatureFlagClient(
        api_url="http://localhost:8000/api/v1",
        api_key="sk_live_demo_feature_flag_key",
    )
    enabled = client.evaluate(
        "new_dashboard",
        "production",
        {"id": "user_123", "email": "ada@example.com", "country": "DE"},
    )
    print({"new_dashboard": enabled})
