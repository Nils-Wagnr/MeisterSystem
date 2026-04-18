import type { TicketPriority, TicketStatus } from "../types";

const statusLabels: Record<TicketStatus, string> = {
  neu: "Neu",
  in_klaerung: "In Klaerung",
  zugewiesen: "Zugewiesen",
  in_bearbeitung: "In Bearbeitung",
  erledigt: "Erledigt",
};

const priorityLabels: Record<TicketPriority, string> = {
  niedrig: "Niedrig",
  mittel: "Mittel",
  hoch: "Hoch",
  kritisch: "Kritisch",
};

export function StatusBadge({ value, type }: { value: TicketStatus | TicketPriority; type: "status" | "priority" }) {
  const label = type === "status" ? statusLabels[value as TicketStatus] : priorityLabels[value as TicketPriority];
  return <span className={`badge badge-${value}`}>{label}</span>;
}
