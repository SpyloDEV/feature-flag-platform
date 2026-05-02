import { useQuery } from "@tanstack/react-query";

export function useDashboardData() {
  return useQuery({
    queryKey: ["dashboard"],
    queryFn: async () => ({
      kpis: [
        { label: "Active flags", value: 38, delta: "+6" },
        { label: "Evaluations", value: "1.8M", delta: "+18%" },
        { label: "Enabled rate", value: "42.6%", delta: "+4.1%" },
        { label: "P95 latency", value: "18ms", delta: "-6ms" },
      ],
      activity: [
        "new_dashboard rollout increased to 35% in production",
        "checkout_v2 kill switch policy check passed",
        "germany_users segment matched 18,402 evaluations today",
        "ai_summary archived in staging after experiment review",
      ],
    }),
  });
}
