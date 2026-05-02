type FlagUser = {
  id: string;
  email?: string;
  country?: string;
  plan?: string;
  custom?: Record<string, unknown>;
};

export async function evaluateFlag<T>(
  apiUrl: string,
  apiKey: string,
  flagKey: string,
  environmentKey: string,
  user: FlagUser,
  defaultValue: T,
): Promise<T> {
  try {
    const response = await fetch(`${apiUrl.replace(/\/$/, "")}/evaluate`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-API-Key": apiKey,
      },
      body: JSON.stringify({
        flag_key: flagKey,
        environment_key: environmentKey,
        user,
        default_value: defaultValue,
      }),
    });

    if (!response.ok) return defaultValue;
    const result = await response.json();
    return result.value ?? defaultValue;
  } catch {
    return defaultValue;
  }
}

void evaluateFlag(
  "http://localhost:8000/api/v1",
  "sk_live_demo_feature_flag_key",
  "new_dashboard",
  "production",
  { id: "user_123", email: "ada@example.com", country: "DE" },
  false,
).then((enabled) => console.log({ new_dashboard: enabled }));
