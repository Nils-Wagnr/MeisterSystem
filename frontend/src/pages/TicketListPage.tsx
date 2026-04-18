import { FormEvent, useEffect, useState } from "react";

import { api } from "../api/client";
import { TicketTable } from "../components/TicketTable";
import { useAuth } from "../hooks/useAuth";
import type { TicketListItem, User } from "../types";

export function TicketListPage() {
  const { token } = useAuth();
  const [tickets, setTickets] = useState<TicketListItem[]>([]);
  const [users, setUsers] = useState<User[]>([]);
  const [filters, setFilters] = useState({
    search: "",
    status: "",
    priority: "",
    assignee_id: "",
    department: "",
  });
  const [error, setError] = useState<string | null>(null);

  async function load() {
    if (!token) return;
    try {
      const [ticketData, userData] = await Promise.all([
        api.listTickets(token, Object.fromEntries(Object.entries(filters).filter(([, value]) => value))),
        api.listUsers(token),
      ]);
      setTickets(ticketData);
      setUsers(userData);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Tickets konnten nicht geladen werden.");
    }
  }

  useEffect(() => {
    void load();
  }, [token]);

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    void load();
  }

  return (
    <div className="page-shell">
      <div className="page-header">
        <div>
          <h1>Ticketliste</h1>
          <p>Suche, Filter und Bereichssicht fuer den operativen Alltag.</p>
        </div>
      </div>

      <section className="panel">
        <form className="filters-grid" onSubmit={handleSubmit}>
          <label>
            Suche
            <input
              placeholder="Titel oder Beschreibung"
              value={filters.search}
              onChange={(event) => setFilters((current) => ({ ...current, search: event.target.value }))}
            />
          </label>
          <label>
            Status
            <select value={filters.status} onChange={(event) => setFilters((current) => ({ ...current, status: event.target.value }))}>
              <option value="">Alle</option>
              <option value="neu">Neu</option>
              <option value="in_klaerung">In Klaerung</option>
              <option value="zugewiesen">Zugewiesen</option>
              <option value="in_bearbeitung">In Bearbeitung</option>
              <option value="erledigt">Erledigt</option>
            </select>
          </label>
          <label>
            Prioritaet
            <select value={filters.priority} onChange={(event) => setFilters((current) => ({ ...current, priority: event.target.value }))}>
              <option value="">Alle</option>
              <option value="niedrig">Niedrig</option>
              <option value="mittel">Mittel</option>
              <option value="hoch">Hoch</option>
              <option value="kritisch">Kritisch</option>
            </select>
          </label>
          <label>
            Mitarbeitende
            <select value={filters.assignee_id} onChange={(event) => setFilters((current) => ({ ...current, assignee_id: event.target.value }))}>
              <option value="">Alle</option>
              {users.map((entry) => (
                <option key={entry.id} value={entry.id}>
                  {entry.name}
                </option>
              ))}
            </select>
          </label>
          <label>
            Abteilung
            <select value={filters.department} onChange={(event) => setFilters((current) => ({ ...current, department: event.target.value }))}>
              <option value="">Alle</option>
              <option value="schlosserei">Schlosserei</option>
              <option value="elektrowerkstatt">Elektrowerkstatt</option>
            </select>
          </label>
          <button type="submit" className="button primary">
            Filter anwenden
          </button>
        </form>
      </section>

      {error && <div className="error-box">{error}</div>}

      <section className="panel">
        <TicketTable tickets={tickets} />
      </section>
    </div>
  );
}
