import { useEffect, useState } from "react";

import { api } from "../api/client";
import { useAuth } from "../hooks/useAuth";
import type { ReportSummary } from "../types";

const departmentLabels = {
  schlosserei: "Schlosserei",
  elektrowerkstatt: "Elektrowerkstatt",
};

export function ReportingPage() {
  const { token } = useAuth();
  const [summary, setSummary] = useState<ReportSummary | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!token) return;
    const authToken = token;
    async function load() {
      try {
        const report = await api.getReportSummary(authToken);
        setSummary(report);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Reporting konnte nicht geladen werden.");
      }
    }

    void load();
  }, [token]);

  return (
    <div className="page-shell">
      <div className="page-header">
        <div>
          <h1>Reporting</h1>
          <p>Einfache Kennzahlen zu offenen Tickets, Bearbeitungszeit und Auslastung.</p>
        </div>
      </div>

      {error && <div className="error-box">{error}</div>}

      <section className="stats-grid">
        <article className="stat-card">
          <span>Scope</span>
          <strong>{summary?.scope_department ? departmentLabels[summary.scope_department] : "Persoenliche Sicht"}</strong>
        </article>
        <article className="stat-card">
          <span>Offen</span>
          <strong>{summary?.visible_open_tickets ?? "-"}</strong>
        </article>
        <article className="stat-card">
          <span>Erledigt</span>
          <strong>{summary?.visible_closed_tickets ?? "-"}</strong>
        </article>
        <article className="stat-card">
          <span>Durchschnitt Abschluss</span>
          <strong>
            {summary?.average_completion_minutes ? `${Math.round(summary.average_completion_minutes)} min` : "n. v."}
          </strong>
        </article>
      </section>

      <section className="panel">
        <div className="panel-head">
          <h2>Auslastung Mitarbeitende</h2>
          <span>auf Basis erfasster Arbeitszeiten</span>
        </div>
        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>Name</th>
                <th>Bereich</th>
                <th>Minuten</th>
                <th>Tickets</th>
              </tr>
            </thead>
            <tbody>
              {summary?.workloads.map((entry) => (
                <tr key={entry.employee_id}>
                  <td>{entry.employee_name}</td>
                  <td>{departmentLabels[entry.department]}</td>
                  <td>{entry.total_minutes}</td>
                  <td>{entry.ticket_count}</td>
                </tr>
              ))}
            </tbody>
          </table>
          {!summary?.workloads.length && <div className="empty-state">Noch keine Arbeitszeiten fuer die aktuelle Sicht vorhanden.</div>}
        </div>
      </section>
    </div>
  );
}
