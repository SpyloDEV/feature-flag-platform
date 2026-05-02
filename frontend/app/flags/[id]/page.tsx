import { DashboardShell } from "@/components/layout/dashboard-shell";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Table, Td, Th } from "@/components/ui/table";

const rules = [
  { priority: 10, type: "segment_targeting", match: "germany_users", value: "true" },
  { priority: 20, type: "percentage_rollout", match: "35% deterministic", value: "true" },
  { priority: 99, type: "default", match: "all remaining users", value: "false" },
];

export default function FlagDetailPage() {
  return (
    <DashboardShell
      title="new_dashboard"
      description="Production rollout controls, targeting rules, variants, and evaluation health for this flag."
      action={<Button>Save Changes</Button>}
    >
      <div className="grid gap-4 xl:grid-cols-[1fr_0.7fr]">
        <Card>
          <CardHeader>
            <CardTitle>Rule Builder</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid gap-3 md:grid-cols-3">
              <Input defaultValue="production" aria-label="Environment" />
              <Input defaultValue="percentage_rollout" aria-label="Rule type" />
              <Input defaultValue="35" aria-label="Rollout percentage" />
            </div>
            <div className="h-2 rounded-full bg-muted">
              <div className="h-2 w-[35%] rounded-full bg-primary" />
            </div>
            <Table>
              <thead>
                <tr>
                  <Th>Priority</Th>
                  <Th>Rule</Th>
                  <Th>Match</Th>
                  <Th>Value</Th>
                </tr>
              </thead>
              <tbody>
                {rules.map((rule) => (
                  <tr key={rule.priority}>
                    <Td>{rule.priority}</Td>
                    <Td>{rule.type}</Td>
                    <Td>{rule.match}</Td>
                    <Td>{rule.value}</Td>
                  </tr>
                ))}
              </tbody>
            </Table>
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle>Rollout Risk</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <Badge tone="active">healthy</Badge>
            <p className="text-sm text-muted-foreground">
              Production rollout is below the 50% admin approval threshold and has a
              kill-switch rule available.
            </p>
            <Button variant="danger" className="w-full">
              Trigger Kill Switch
            </Button>
          </CardContent>
        </Card>
      </div>
    </DashboardShell>
  );
}
