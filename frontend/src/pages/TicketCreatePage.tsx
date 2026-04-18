import { FormEvent, useState } from "react";
import { useNavigate } from "react-router-dom";

import { api } from "../api/client";
import { useAuth } from "../hooks/useAuth";

const departmentLabels = {
  schlosserei: "Schlosserei",
  elektrowerkstatt: "Elektrowerkstatt",
};

export function TicketCreatePage() {
  const { token, user } = useAuth();
  const navigate = useNavigate();
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!token || !user) return;

    setSubmitting(true);
    setError(null);
    try {
      const ticket = await api.createTicket(token, {
        title,
        description,
        department: user.department,
      });
      navigate(`/tickets/${ticket.id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Ticket konnte nicht erstellt werden.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="page-shell">
      <div className="page-header">
        <div>
          <h1>Neues Ticket</h1>
          <p>Erfassung einer neuen Stoerung oder Anforderung im eigenen Bereich.</p>
        </div>
      </div>

      <section className="panel narrow">
        <form className="form-grid" onSubmit={handleSubmit}>
          <label>
            Titel
            <input value={title} onChange={(event) => setTitle(event.target.value)} required minLength={3} />
          </label>

          <label>
            Abteilung
            <input value={user ? departmentLabels[user.department] : ""} disabled />
          </label>

          <label className="full-width">
            Beschreibung
            <textarea value={description} onChange={(event) => setDescription(event.target.value)} required minLength={5} rows={8} />
          </label>

          {error && <div className="error-box full-width">{error}</div>}

          <button type="submit" className="button primary" disabled={submitting}>
            {submitting ? "Speichern..." : "Ticket anlegen"}
          </button>
        </form>
      </section>
    </div>
  );
}
