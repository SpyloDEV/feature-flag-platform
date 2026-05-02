import { DashboardShell } from "@/components/layout/dashboard-shell";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, Td, Th } from "@/components/ui/table";

const projects = [
  { name: "Growth Platform", key: "growth-platform", flags: 18, role: "owner" },
  { name: "Checkout", key: "checkout", flags: 11, role: "admin" },
  { name: "AI Workspace", key: "ai-workspace", flags: 9, role: "developer" },
];

export default function ProjectsPage() {
  return (
    <DashboardShell
      title="Projects"
      description="Organize flags, environments, API keys, segments, and rollout ownership by product surface."
      action={<Button>Create Project</Button>}
    >
      <Card>
        <CardHeader>
          <CardTitle>Project Registry</CardTitle>
        </CardHeader>
        <CardContent>
          <Table>
            <thead>
              <tr>
                <Th>Name</Th>
                <Th>Key</Th>
                <Th>Flags</Th>
                <Th>Role</Th>
              </tr>
            </thead>
            <tbody>
              {projects.map((project) => (
                <tr key={project.key}>
                  <Td className="font-medium">{project.name}</Td>
                  <Td className="font-mono text-muted-foreground">{project.key}</Td>
                  <Td>{project.flags}</Td>
                  <Td>
                    <Badge tone="active">{project.role}</Badge>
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
