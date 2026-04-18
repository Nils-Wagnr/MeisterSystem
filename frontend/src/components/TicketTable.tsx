import { Link } from "react-router-dom";

import { StatusBadge } from "./StatusBadge";
import type { TicketListItem } from "../types";

const departmentLabels = {
  schlosserei: "Schlosserei",
  elektrowerkstatt: "Elektrowerkstatt",
};

export function TicketTable({ tickets }: { tickets: TicketListItem[] }) {
  if (!tickets.length) {
    return <div className="empty-state">Keine Tickets fuer die aktuelle Auswahl gefunden.</div>;
  }

  return (
    <div className="table-wrap">
      <table className="data-table">
        <thead>
          <tr>
            <th>ID</th>
            <th>Titel</th>
            <th>Bereich</th>
            <th>Status</th>
            <th>Prioritaet</th>
            <th>Erstellt von</th>
            <th>Zugewiesen an</th>
            <th>Aktualisiert</th>
          </tr>
        </thead>
        <tbody>
          {tickets.map((ticket) => (
            <tr key={ticket.id}>
              <td>#{ticket.id}</td>
              <td>
                <Link to={`/tickets/${ticket.id}`}>{ticket.title}</Link>
              </td>
              <td>{departmentLabels[ticket.department]}</td>
              <td>
                <StatusBadge value={ticket.status} type="status" />
              </td>
              <td>
                <StatusBadge value={ticket.priority} type="priority" />
              </td>
              <td>{ticket.created_by.name}</td>
              <td>{ticket.assigned_to?.name ?? "Nicht zugewiesen"}</td>
              <td>{new Date(ticket.updated_at).toLocaleString("de-DE")}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
