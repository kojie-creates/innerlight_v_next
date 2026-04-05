import { NavLink, Outlet } from "react-router-dom";
import { MessageSquare, Users, Clock, HomeIcon } from "lucide-react";

const nav = [
  { to: "/", label: "Home", icon: HomeIcon, end: true },
  { to: "/chat", label: "Chat", icon: MessageSquare, end: false },
  { to: "/agents", label: "Agents", icon: Users, end: false },
  { to: "/sessions", label: "Sessions", icon: Clock, end: false },
];

export default function Shell() {
  return (
    <div className="flex h-screen bg-background">
      {/* Sidebar */}
      <aside className="w-56 border-r border-border flex flex-col py-6 px-3 gap-1">
        <div className="px-3 mb-6">
          <span className="text-lg font-semibold tracking-tight">InnerLight</span>
        </div>
        {nav.map(({ to, label, icon: Icon, end }) => (
          <NavLink
            key={to}
            to={to}
            end={end}
            className={({ isActive }) =>
              [
                "flex items-center gap-3 px-3 py-2 rounded-md text-sm transition-colors",
                isActive
                  ? "bg-accent text-accent-foreground font-medium"
                  : "text-muted-foreground hover:bg-accent hover:text-accent-foreground",
              ].join(" ")
            }
          >
            <Icon size={16} />
            {label}
          </NavLink>
        ))}
      </aside>

      {/* Main content */}
      <main className="flex-1 overflow-auto">
        <Outlet />
      </main>
    </div>
  );
}
