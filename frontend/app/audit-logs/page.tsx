import { DashboardShell } from "@/components/layout/dashboard-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, Td, Th } from "@/components/ui/table";

const logs = [
  { action: "flag_created", actor: "platform@example.com", target: "new_dashboard", time: "4 min ago" },
  { action: "rollout_changed", actor: "product@example.com", target: "checkout_v2", time: "18 min ago" },
  { action: "api_key_created", actor: "platform@example.com", target: "Production SDK", time: "22 min ago" },
  { action: "segment_created", actor: "growth@example.com", target: "germany_users", time: "41 min ago" },
];

export default function AuditLogsPage() {
  return (
    <DashboardShell
      title="Audit Logs"
      description="Review every flag, rule, rollout, segment, environment, and API key change across the platform."
    >
      <Card>
        <CardHeader>
          <CardTitle>Recent Activity</CardTitle>
        </CardHeader>
        <CardContent>
          <Table>
            <thead>
              <tr>
                <Th>Action</Th>
                <Th>Actor</Th>
                <Th>Target</Th>
                <Th>Time</Th>
              </tr>
            </thead>
            <tbody>
              {logs.map((log) => (
                <tr key={`${log.action}-${log.time}`}>
                  <Td className="font-medium">{log.action}</Td>
                  <Td>{log.actor}</Td>
                  <Td>{log.target}</Td>
                  <Td className="text-muted-foreground">{log.time}</Td>
                </tr>
              ))}
            </tbody>
          </Table>
        </CardContent>
      </Card>
    </DashboardShell>
  );
}
