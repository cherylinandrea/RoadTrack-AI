"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { LayoutDashboard, Map, BarChart3, Wrench, Ambulance, MessageSquare, AlertTriangle, TrendingDown } from "lucide-react";

const NAV = [
  { href: "/dashboard",             icon: LayoutDashboard, label: "Overview"         },
  { href: "/dashboard/map",         icon: Map,             label: "Live Map"          },
  { href: "/dashboard/analytics",   icon: BarChart3,       label: "Road Analytics"    },
  { href: "/dashboard/forecast",    icon: TrendingDown,    label: "Forecast (AI)",  badge: "AI" },
  { href: "/dashboard/maintenance", icon: Wrench,          label: "Maintenance"       },
  { href: "/dashboard/emergency",   icon: Ambulance,       label: "Emergency Routing" },
  { href: "/dashboard/reports",     icon: MessageSquare,   label: "Citizen Reports"   },
];

export default function Sidebar() {
  const path = usePathname();
  return (
    <aside className="fixed top-0 left-0 h-screen w-60 bg-slate-900 border-r border-slate-700 flex flex-col z-50">
      <div className="p-5 border-b border-slate-700">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 bg-blue-600 rounded-lg flex items-center justify-center">
            <AlertTriangle size={18} className="text-white" />
          </div>
          <div>
            <p className="text-white font-bold text-sm leading-tight">RoadSense AI</p>
            <p className="text-slate-400 text-xs">Road Management Platform</p>
          </div>
        </div>
      </div>
      <nav className="flex-1 p-3 space-y-1">
        {NAV.map(({ href, icon: Icon, label, badge }) => {
          const active = path === href || (href !== "/dashboard" && path.startsWith(href));
          return (
            <Link key={href} href={href} className={`flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm transition-colors ${active ? "bg-blue-600 text-white font-medium" : "text-slate-400 hover:bg-slate-800 hover:text-slate-200"}`}>
              <Icon size={17} />
              {label}
              {badge && <span className="ml-auto text-xs bg-purple-600 text-white px-1.5 py-0.5 rounded">{badge}</span>}
            </Link>
          );
        })}
      </nav>
      <div className="p-4 border-t border-slate-700">
        <Link href="/report" className="block w-full text-center bg-orange-600 hover:bg-orange-500 text-white text-sm font-medium py-2.5 rounded-lg transition-colors">
          + Report Road Damage
        </Link>
      </div>
    </aside>
  );
}
