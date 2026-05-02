import { DashboardShell } from "@/components/layout/dashboard-shell";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Table, Td, Th } from "@/components/ui/table";

const segments = [
  { key: "beta_users", condition: "plan equals beta", matches: "8.4k" },
  { key: "germany_users", condition: "country equals DE", matches: "18.4k" },
  { key: "pro_plan_users", condition: "plan equals pro", matches: "41.9k" },
];

export default function SegmentsPage() {
  return (
    <DashboardShell
      title="Segments"
      description="Build reusable targeting groups from user, account, plan, country, and custom attributes."
      action={<Button>Create Segment</Button>}
    >
      <div className="grid gap-4 xl:grid-cols-[0.8fr_1.2fr]">
        <Card>
          <CardHeader>
            <CardTitle>Segment Builder</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <Input defaultValue="country" aria-label="Attribute" />
            <Input defaultValue="equals" aria-label="Operator" />
            <Input defaultValue="DE" aria-label="Value" />
            <Button className="w-full">Save Segment</Button>
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle>Reusable Segments</CardTitle>
          </CardHeader>
          <CardContent>
            <Table>
              <thead>
                <tr>
                  <Th>Key</Th>
                  <Th>Condition</Th>
                  <Th>Matched Users</Th>
                </tr>
              </thead>
              <tbody>
                {segments.map((segment) => (
                  <tr key={segment.key}>
                    <Td className="font-mono">{segment.key}</Td>
                    <Td>{segment.condition}</Td>
                    <Td>{segment.matches}</Td>
                  </tr>
                ))}
              </tbody>
            </Table>
          </CardContent>
        </Card>
      </div>
    </DashboardShell>
  );
}
