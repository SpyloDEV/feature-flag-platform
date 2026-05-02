import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

const logs = [
  "[10:42:01] evaluate flag=new_dashboard env=production reason=percentage_rollout",
  "[10:42:02] rollout flag=checkout_v2 changed=25% actor=product@example.com",
  "[10:42:03] segment flag=ai_summary segment=pro_plan_users matched=true",
  "[10:42:04] policy flag=payments_v3 code=production_rollout_requires_admin",
];

export function LiveLogViewer() {
  return (
    <Card>
      <CardHeader>
          <CardTitle>Realtime Evaluation Events</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="rounded-md border bg-slate-950 p-4 font-mono text-xs text-cyan-100">
          {logs.map((line) => (
            <p key={line} className="py-1">
              {line}
            </p>
          ))}
        </div>
      </CardContent>
    </Card>
  );
}
