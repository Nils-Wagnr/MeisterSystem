import { FormEvent, useEffect, useMemo, useState } from "react";
import { useParams } from "react-router-dom";

import { api } from "../api/client";
import { StatusBadge } from "../components/StatusBadge";
import { useAuth } from "../hooks/useAuth";
import type { TicketDetail, TicketPriority, TicketStatus, User } from "../types";

const departmentLabels = {
  schlosserei: "Schlosserei",
  elektrowerkstatt: "Elektrowerkstatt",
};

const actionLabels: Record<string, string> = {
  ticket_erstellt: "Ticket erstellt",
  ticket_bearbeitet: "Ticket bearbeitet",
  prioritaet_geaendert: "Prioritaet geaendert",
  ticket_zugewiesen: "Ticket zugewiesen",
  status_geaendert: "Status geaendert",
  kommentar_hinzugefuegt: "Kommentar hinzugefuegt",
  arbeitszeit_erfasst: "Arbeitszeit erfasst",
};

function getStatusOptions(role: string | undefined, ticket: TicketDetail | null, currentUserId: number | undefined): TicketStatus[] {
  if (!ticket) {
    return [];
  }

  const allowedTransitions: Record<TicketStatus, TicketStatus[]> = {
    neu: ["in_klaerung", "zugewiesen"],
    in_klaerung: ["zugewiesen", "erledigt"],
    zugewiesen: ["in_klaerung", "in_bearbeitung", "erledigt"],
    in_bearbeitung: ["in_klaerung", "erledigt"],
    erledigt: [],
  };

  if (role === "werkstattleiter") {
    return [ticket.status, ...allowedTransitions[ticket.status]];
  }

  if (role === "bereichsleiter" && ticket.status !== "erledigt") {
    return ticket.status === "in_klaerung" ? ["in_klaerung"] : [ticket.status, "in_klaerung"];
  }

  if (role === "mitarbeitende" && ticket.assigned_to?.id === currentUserId) {
    if (ticket.status === "zugewiesen") return ["zugewiesen", "in_bearbeitung", "erledigt"];
    if (ticket.status === "in_bearbeitung") return ["in_bearbeitung", "erledigt"];
  }

  return [];
}

export function TicketDetailPage() {
  const { ticketId } = useParams();
  const { token, user } = useAuth();
  const [ticket, setTicket] = useState<TicketDetail | null>(null);
  const [users, setUsers] = useState<User[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);
  const [editTitle, setEditTitle] = useState("");
  const [editDescription, setEditDescription] = useState("");
  const [commentText, setCommentText] = useState("");
  const [isQuestion, setIsQuestion] = useState(false);
  const [workMinutes, setWorkMinutes] = useState("60");
  const [workNote, setWorkNote] = useState("");
  const [selectedStatus, setSelectedStatus] = useState<TicketStatus>("neu");
  const [selectedPriority, setSelectedPriority] = useState<TicketPriority>("mittel");
  const [selectedAssignee, setSelectedAssignee] = useState("");

  const statusOptions = useMemo(() => getStatusOptions(user?.role, ticket, user?.id), [ticket, user?.id, user?.role]);

  async function load() {
    if (!token || !ticketId) return;
    try {
      const [ticketData, userData] = await Promise.all([api.getTicket(token, Number(ticketId)), api.listUsers(token)]);
      setTicket(ticketData);
      setUsers(userData);
      setEditTitle(ticketData.title);
      setEditDescription(ticketData.description);
      setSelectedStatus(ticketData.status);
      setSelectedPriority(ticketData.priority);
      setSelectedAssignee(ticketData.assigned_to?.id ? String(ticketData.assigned_to.id) : "");
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Ticket konnte nicht geladen werden.");
    }
  }

  useEffect(() => {
    void load();
  }, [token, ticketId]);

  useEffect(() => {
    if (!ticket) return;
    const nextOptions = getStatusOptions(user?.role, ticket, user?.id);
    if (nextOptions.length && !nextOptions.includes(selectedStatus)) {
      setSelectedStatus(nextOptions[0]);
    }
  }, [ticket, user?.id, user?.role, selectedStatus]);

  async function runAction(action: () => Promise<void>) {
    setSaving(true);
    setError(null);
    try {
      await action();
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Aktion konnte nicht ausgefuehrt werden.");
    } finally {
      setSaving(false);
    }
  }

  if (!ticket) {
    return <div className="page-shell">{error ? <div className="error-box">{error}</div> : "Ticket wird geladen..."}</div>;
  }

  const currentTicket = ticket;
  const canEditTicket = user?.role === "werkstattleiter" || (user?.role === "meister" && currentTicket.created_by.id === user.id);
  const canManage = user?.role === "werkstattleiter";
  const canTrackTime = user?.role === "mitarbeitende" && currentTicket.assigned_to?.id === user.id;
  const availableEmployees = users.filter((entry) => entry.role === "mitarbeitende" && entry.department === currentTicket.department);

  async function submitTicketUpdate(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!token) return;
    await runAction(async () => {
      await api.updateTicket(token, currentTicket.id, { title: editTitle, description: editDescription });
    });
  }

  async function submitComment(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!token) return;
    await runAction(async () => {
      await api.addComment(token, currentTicket.id, { text: commentText, is_question: isQuestion });
      setCommentText("");
      setIsQuestion(false);
    });
  }

  async function submitWorklog(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!token) return;
    await runAction(async () => {
      await api.addWorklog(token, currentTicket.id, { minutes: Number(workMinutes), note: workNote });
      setWorkNote("");
    });
  }

  return (
    <div className="page-shell">
      <div className="page-header">
        <div>
          <h1>
            Ticket #{ticket.id}: {ticket.title}
            
          </h1>
          <p>Detailansicht mit Stammdaten, Kommunikation, Historie und Zeiterfassung.</p>
        </div>
      </div>

      {error && <div className="error-box">{error}</div>}

      <section className="detail-grid">
        <article className="panel">
          <div className="meta-grid">
            <div>
              <span className="meta-label">Status</span>
              <StatusBadge value={currentTicket.status} type="status" />
            </div>
            <div>
              <span className="meta-label">Prioritaet</span>
              <StatusBadge value={currentTicket.priority} type="priority" />
            </div>
            <div>
              <span className="meta-label">Abteilung</span>
              <strong>{departmentLabels[currentTicket.department]}</strong>
            </div>
            <div>
              <span className="meta-label">Erstellt von</span>
              <strong>{currentTicket.created_by.name}</strong>
            </div>
            <div>
              <span className="meta-label">Zugewiesen an</span>
              <strong>{currentTicket.assigned_to?.name ?? "Nicht zugewiesen"}</strong>
            </div>
            <div>
              <span className="meta-label">Aktualisiert</span>
              <strong>{new Date(currentTicket.updated_at).toLocaleString("de-DE")}</strong>
            </div>
          </div>

          {canEditTicket && (
            <form className="form-grid section-top" onSubmit={submitTicketUpdate}>
              <h2>Ticketdaten bearbeiten</h2>
              <label>
                Titel
                <input value={editTitle} onChange={(event) => setEditTitle(event.target.value)} required />
              </label>
              <label className="full-width">
                Beschreibung
                <textarea value={editDescription} onChange={(event) => setEditDescription(event.target.value)} rows={6} required />
              </label>
              <button className="button primary" type="submit" disabled={saving}>
                Ticket speichern
              </button>
            </form>
          )}

          {canManage && (
            <div className="action-grid section-top">
              <div className="panel subtle">
                <h2>Zuweisung</h2>
                <div className="inline-form">
                  <select value={selectedAssignee} onChange={(event) => setSelectedAssignee(event.target.value)}>
                    <option value="">Mitarbeitende auswaehlen</option>
                    {availableEmployees.map((entry) => (
                      <option key={entry.id} value={entry.id}>
                        {entry.name}
                      </option>
                    ))}
                  </select>
                  <button
                    type="button"
                    className="button secondary"
                    disabled={saving || !selectedAssignee}
                    onClick={() =>
                      void runAction(async () => {
                        await api.assignTicket(token as string, currentTicket.id, Number(selectedAssignee));
                      })
                    }
                  >
                    Zuweisen
                  </button>
                </div>
              </div>

              <div className="panel subtle">
                <h2>Prioritaet</h2>
                <div className="inline-form">
                  <select value={selectedPriority} onChange={(event) => setSelectedPriority(event.target.value as TicketPriority)}>
                    <option value="niedrig">Niedrig</option>
                    <option value="mittel">Mittel</option>
                    <option value="hoch">Hoch</option>
                    <option value="kritisch">Kritisch</option>
                  </select>
                  <button
                    type="button"
                    className="button secondary"
                    disabled={saving}
                    onClick={() =>
                      void runAction(async () => {
                        await api.updatePriority(token as string, currentTicket.id, selectedPriority);
                      })
                    }
                  >
                    Prioritaet speichern
                  </button>
                </div>
              </div>
            </div>
          )}

          {statusOptions.length > 0 && (
            <div className="panel subtle section-top">
              <h2>Status aendern</h2>
              <div className="inline-form">
                <select value={selectedStatus} onChange={(event) => setSelectedStatus(event.target.value as TicketStatus)}>
                  {statusOptions.map((option) => (
                    <option key={option} value={option}>
                      {option.split("_").join(" ")}
                    </option>
                  ))}
                </select>
                <button
                  type="button"
                  className="button secondary"
                  disabled={saving}
                  onClick={() =>
                    void runAction(async () => {
                      await api.updateStatus(token as string, currentTicket.id, selectedStatus);
                    })
                  }
                >
                  Status speichern
                </button>
              </div>
            </div>
          )}
        </article>

        <article className="panel">
          <h2>Kommentare und Rueckfragen</h2>
          <form className="form-grid section-top" onSubmit={submitComment}>
            <label className="full-width">
              Neuer Eintrag
              <textarea value={commentText} onChange={(event) => setCommentText(event.target.value)} rows={4} required />
            </label>
            <label className="checkbox">
              <input type="checkbox" checked={isQuestion} onChange={(event) => setIsQuestion(event.target.checked)} />
              Als Rueckfrage markieren
            </label>
            <button className="button primary" type="submit" disabled={saving}>
              Kommentar speichern
            </button>
          </form>

          <div className="timeline">
            {currentTicket.comments.map((comment) => (
              <div key={comment.id} className="timeline-item">
                <div className="timeline-head">
                  <strong>{comment.author.name}</strong>
                  <span>{new Date(comment.created_at).toLocaleString("de-DE")}</span>
                </div>
                {comment.is_question && <span className="badge badge-in_klaerung">Rueckfrage</span>}
                <p>{comment.text}</p>
              </div>
            ))}
            {!currentTicket.comments.length && <div className="empty-state">Noch keine Kommentare vorhanden.</div>}
          </div>
        </article>
      </section>

      <section className="detail-grid">
        <article className="panel">
          <h2>Arbeitszeiten</h2>
          {canTrackTime && (
            <form className="form-grid section-top" onSubmit={submitWorklog}>
              <label>
                Minuten
                <input value={workMinutes} onChange={(event) => setWorkMinutes(event.target.value)} type="number" min={1} max={720} required />
              </label>
              <label className="full-width">
                Notiz
                <textarea value={workNote} onChange={(event) => setWorkNote(event.target.value)} rows={3} />
              </label>
              <button className="button primary" type="submit" disabled={saving}>
                Zeit buchen
              </button>
            </form>
          )}

          <div className="timeline">
            {currentTicket.worklogs.map((entry) => (
              <div key={entry.id} className="timeline-item">
                <div className="timeline-head">
                  <strong>{entry.employee.name}</strong>
                  <span>{new Date(entry.recorded_at).toLocaleString("de-DE")}</span>
                </div>
                <p>{entry.minutes} Minuten</p>
                {entry.note && <p>{entry.note}</p>}
              </div>
            ))}
            {!currentTicket.worklogs.length && <div className="empty-state">Noch keine Arbeitszeiten erfasst.</div>}
          </div>
        </article>

        <article className="panel">
          <h2>Historie</h2>
          <div className="timeline">
            {currentTicket.history.map((entry) => (
              <div key={entry.id} className="timeline-item">
                <div className="timeline-head">
                  <strong>{actionLabels[entry.action] ?? entry.action}</strong>
                  <span>{new Date(entry.timestamp).toLocaleString("de-DE")}</span>
                </div>
                <p>Durch: {entry.performed_by.name}</p>
                {(entry.old_value || entry.new_value) && (
                  <p>
                    {entry.old_value ? `${entry.old_value} -> ` : ""}
                    {entry.new_value ?? ""}
                  </p>
                )}
              </div>
            ))}
          </div>
        </article>
      </section>
    </div>
  );
}
