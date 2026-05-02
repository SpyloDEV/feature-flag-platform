import { DashboardShell } from "@/components/layout/dashboard-shell";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, Td, Th } from "@/components/ui/table";

const keys = [
  { name: "Production SDK", prefix: "sk_live_a9f2", scope: "production", status: "active" },
  { name: "Staging QA", prefix: "sk_live_7c21", scope: "staging", status: "active" },
  { name: "Legacy Mobile", prefix: "sk_live_1b90", scope: "production", status: "revoked" },
];

export default function ApiKeysPage() {
  return (
    <DashboardShell
      title="API Keys"
      description="Issue scoped SDK credentials for evaluation traffic without exposing raw key material after creation."
      action={<Button>Create API Key</Button>}
    >
      <Card>
        <CardHeader>
          <CardTitle>SDK Credentials</CardTitle>
        </CardHeader>
        <CardContent>
          <Table>
            <thead>
              <tr>
                <Th>Name</Th>
                <Th>Prefix</Th>
                <Th>Scope</Th>
                <Th>Status</Th>
              </tr>
            </thead>
            <tbody>
              {keys.map((key) => (
                <tr key={key.prefix}>
                  <Td className="font-medium">{key.name}</Td>
                  <Td className="font-mono">{key.prefix}...</Td>
                  <Td>{key.scope}</Td>
                  <Td>
                    <Badge tone={key.status === "active" ? "active" : "revoked"}>
                      {key.status}
                    </Badge>
                  </Td>
                </tr>
              ))}
            </tbody>
          </Table>
        </CardContent>
      </Card>
    </DashboardShell>
  );
}
