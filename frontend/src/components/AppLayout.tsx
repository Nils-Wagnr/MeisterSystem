import { Link, NavLink, Outlet } from "react-router-dom";

import { useAuth } from "../hooks/useAuth";

const roleLabels = {
  meister: "Meister",
  werkstattleiter: "Werkstattleiter",
  mitarbeitende: "Mitarbeitende",
  bereichsleiter: "Bereichsleiter",
};

const departmentLabels = {
  schlosserei: "Schlosserei",
  elektrowerkstatt: "Elektrowerkstatt",
};

export function AppLayout() {
  const { user, logout } = useAuth();

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <Link to="/" className="brand">
          <span className="brand-mark">WT</span>
          <div>
            <strong>Werkstatt Ticketsystem</strong>
            <p>Schlosserei & Elektrowerkstatt</p>
          </div>
        </Link>

        <nav className="nav">
          <NavLink to="/">Dashboard</NavLink>
          <NavLink to="/tickets">Tickets</NavLink>
          <NavLink to="/reporting">Reporting</NavLink>
          {user?.role === "meister" && <NavLink to="/tickets/neu">Neues Ticket</NavLink>}
        </nav>

        {user && (
          <div className="sidebar-user">
            <p>{user.name}</p>
            <small>
              {roleLabels[user.role]} / {departmentLabels[user.department]}
            </small>
            <button type="button" className="button ghost" onClick={logout}>
              Abmelden
            </button>
          </div>
        )}
      </aside>

      <main className="content">
        <Outlet />
      </main>
    </div>
  );
}
