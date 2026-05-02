import Link from "next/link";
import {
  ChartSpline,
  ClipboardList,
  Flag,
  KeyRound,
  Layers,
  LayoutDashboard,
  ListChecks,
  Settings,
  Split,
} from "lucide-react";

const items = [
  { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { href: "/projects", label: "Projects", icon: Layers },
  { href: "/flags", label: "Flags", icon: Flag },
  { href: "/segments", label: "Segments", icon: Split },
  { href: "/analytics", label: "Analytics", icon: ChartSpline },
  { href: "/api-keys", label: "API Keys", icon: KeyRound },
  { href: "/audit-logs", label: "Audit Logs", icon: ClipboardList },
  { href: "/settings", label: "Settings", icon: Settings },
];

export function Sidebar() {
  return (
    <aside className="hidden min-h-screen w-72 border-r bg-card/70 px-4 py-5 lg:block">
      <Link href="/dashboard" className="mb-8 flex items-center gap-3 px-2">
        <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary text-primary-foreground">
          <ListChecks className="h-5 w-5" />
        </div>
        <div>
          <p className="text-sm font-semibold">FlagForge</p>
          <p className="text-xs text-muted-foreground">Feature Flag Platform</p>
        </div>
      </Link>
      <nav className="space-y-1">
        {items.map((item) => (
          <Link
            key={item.href}
            href={item.href}
            className="flex items-center gap-3 rounded-md px-3 py-2.5 text-sm text-muted-foreground transition hover:bg-muted hover:text-foreground"
          >
            <item.icon className="h-4 w-4" />
            {item.label}
          </Link>
        ))}
      </nav>
    </aside>
  );
}
