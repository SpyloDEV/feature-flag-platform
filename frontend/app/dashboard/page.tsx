import { DashboardOverview } from "@/components/dashboard/dashboard-overview";
import { DashboardShell } from "@/components/layout/dashboard-shell";
import { Button } from "@/components/ui/button";

export default function DashboardPage() {
  return (
    <DashboardShell
      title="Feature Rollout Overview"
      description="Monitor flag usage, rollout health, targeting rules, API evaluation latency, and audit activity from one internal platform."
      action={<Button>Create Flag</Button>}
    >
      <DashboardOverview />
    </DashboardShell>
  );
}
