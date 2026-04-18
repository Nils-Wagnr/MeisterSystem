export type Role = "meister" | "werkstattleiter" | "mitarbeitende" | "bereichsleiter";
export type Department = "schlosserei" | "elektrowerkstatt";
export type TicketStatus = "neu" | "in_klaerung" | "zugewiesen" | "in_bearbeitung" | "erledigt";
export type TicketPriority = "niedrig" | "mittel" | "hoch" | "kritisch";

export interface User {
  id: number;
  name: string;
  username: string;
  email: string | null;
  role: Role;
  department: Department;
  created_at: string;
  is_active: boolean;
}

export interface Comment {
  id: number;
  text: string;
  is_question: boolean;
  created_at: string;
  author: User;
}

export interface WorkLog {
  id: number;
  minutes: number;
  note: string | null;
  recorded_at: string;
  employee: User;
}

export interface TicketHistoryEntry {
  id: number;
  action: string;
  old_value: string | null;
  new_value: string | null;
  timestamp: string;
  performed_by: User;
}

export interface TicketListItem {
  id: number;
  title: string;
  description: string;
  status: TicketStatus;
  priority: TicketPriority;
  department: Department;
  created_at: string;
  updated_at: string;
  closed_at: string | null;
  created_by: User;
  assigned_to: User | null;
}

export interface TicketDetail extends TicketListItem {
  comments: Comment[];
  worklogs: WorkLog[];
  history: TicketHistoryEntry[];
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface WorkloadEntry {
  employee_id: number;
  employee_name: string;
  department: Department;
  total_minutes: number;
  ticket_count: number;
}

export interface ReportSummary {
  scope_department: Department | null;
  visible_open_tickets: number;
  visible_closed_tickets: number;
  average_completion_minutes: number | null;
  average_comments_per_ticket: number;
  workloads: WorkloadEntry[];
}
