import Link from "next/link";

import { DashboardShell } from "@/components/layout/dashboard-shell";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, Td, Th } from "@/components/ui/table";

const flags = [
  { id: "flag_new_dashboard", key: "new_dashboard", type: "boolean", status: "active", rollout: "35%" },
  { id: "flag_ai_summary", key: "ai_summary", type: "boolean", status: "active", rollout: "beta segment" },
  { id: "flag_checkout_v2", key: "checkout_v2", type: "json", status: "active", rollout: "25%" },
  { id: "flag_beta_invites", key: "beta_invites", type: "boolean", status: "inactive", rollout: "0%" },
];

export default function FlagsPage() {
  return (
    <DashboardShell
      title="Feature Flags"
      description="Create rollout controls with per-environment rules, targeted segments, kill switches, and deterministic percentages."
      action={<Button>Create Flag</Button>}
    >
      <Card>
        <CardHeader>
          <CardTitle>Flag Inventory</CardTitle>
        </CardHeader>
        <CardContent>
          <Table>
            <thead>
              <tr>
                <Th>Flag Key</Th>
                <Th>Type</Th>
                <Th>Status</Th>
                <Th>Production Rollout</Th>
              </tr>
            </thead>
            <tbody>
              {flags.map((flag) => (
                <tr key={flag.key}>
                  <Td>
                    <Link href={`/flags/${flag.id}`} className="font-mono font-medium text-primary">
                      {flag.key}
                    </Link>
                  </Td>
                  <Td>{flag.type}</Td>
                  <Td>
                    <Badge tone={flag.status === "active" ? "active" : "inactive"}>
                      {flag.status}
                    </Badge>
                  </Td>
                  <Td>{flag.rollout}</Td>
                </tr>
              ))}
            </tbody>
          </Table>
        </CardContent>
      </Card>
    </DashboardShell>
  );
}
