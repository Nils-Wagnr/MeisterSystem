import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { api } from "../api/client";
import { TicketTable } from "../components/TicketTable";
import { useAuth } from "../hooks/useAuth";
import type { ReportSummary, TicketListItem } from "../types";

const roleCopy = {
  meister: "Eigene Meldungen erfassen, Rueckfragen beantworten und den Fortschritt der eigenen Tickets verfolgen.",
  werkstattleiter: "Offene Tickets priorisieren, zuweisen und die operative Abarbeitung steuern.",
  mitarbeitende: "Zugewiesene Tickets bearbeiten, Status pflegen und Arbeitszeiten sauber buchen.",
  bereichsleiter: "Offene Tickets im eigenen Bereich beobachten und Rueckfragen direkt im Vorgang stellen.",
};

export function DashboardPage() {
  const { token, user } = useAuth();
  const [tickets, setTickets] = useState<TicketListItem[]>([]);
  const [summary, setSummary] = useState<ReportSummary | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!token) return;
    const authToken = token;

    async function load() {
      try {
        const [ticketData, reportData] = await Promise.all([api.listTickets(authToken, {}), api.getReportSummary(authToken)]);
        setTickets(ticketData.slice(0, 5));
        setSummary(reportData);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Dashboard konnte nicht geladen werden.");
      }
    }

    void load();
  }, [token]);

  return (
    <div className="page-shell">
      <div className="page-header">
        <div>
          <h1>Dashboard</h1>
          <p>{user ? roleCopy[user.role] : "Willkommen im Werkstattportal."}</p>
        </div>
        {user?.role === "meister" && (
          <Link className="button primary" to="/tickets/neu">
            Ticket erstellen
          </Link>
        )}
      </div>

      {error && <div className="error-box">{error}</div>}

      <section className="stats-grid">
        <article className="stat-card">
          <span>Offene Tickets</span>
          <strong>{summary?.visible_open_tickets ?? "-"}</strong>
        </article>
        <article className="stat-card">
          <span>Erledigte Tickets</span>
          <strong>{summary?.visible_closed_tickets ?? "-"}</strong>
        </article>
        <article className="stat-card">
          <span>Durchschnitt Kommentare</span>
          <strong>{summary?.average_comments_per_ticket ?? "-"}</strong>
        </article>
        <article className="stat-card">
          <span>Durchschnitt Bearbeitungszeit</span>
          <strong>
            {summary?.average_completion_minutes ? `${Math.round(summary.average_completion_minutes)} min` : "n. v."}
          </strong>
        </article>
      </section>

      <section className="panel">
        <div className="panel-head">
          <h2>Zuletzt sichtbare Tickets</h2>
          <Link to="/tickets">Alle Tickets oeffnen</Link>
        </div>
        <TicketTable tickets={tickets} />
      </section>
    </div>
  );
}
