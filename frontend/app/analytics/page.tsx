import { ExecutionChart } from "@/components/charts/execution-chart";
import { KpiCard } from "@/components/dashboard/kpi-card";
import { DashboardShell } from "@/components/layout/dashboard-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

export default function AnalyticsPage() {
  return (
    <DashboardShell
      title="Usage Analytics"
      description="Track evaluation volume, enabled rates, environment usage, latency, error rates, and rollout adoption."
    >
      <div className="space-y-4">
        <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
          <KpiCard label="Total evaluations" value="1.8M" delta="+18%" />
          <KpiCard label="Enabled decisions" value="42.6%" delta="+4.1%" />
          <KpiCard label="Error rate" value="0.03%" delta="-0.01%" />
          <KpiCard label="P95 latency" value="18ms" delta="-6ms" />
        </div>
        <Card>
          <CardHeader>
            <CardTitle>Evaluation Volume</CardTitle>
          </CardHeader>
          <CardContent>
            <ExecutionChart />
          </CardContent>
        </Card>
      </div>
    </DashboardShell>
  );
}
