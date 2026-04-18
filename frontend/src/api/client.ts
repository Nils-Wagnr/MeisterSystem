import type {
  LoginResponse,
  ReportSummary,
  TicketDetail,
  TicketListItem,
  TicketPriority,
  TicketStatus,
  User,
} from "../types";

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "/api";

async function request<T>(path: string, options: RequestInit = {}, token?: string | null): Promise<T> {
  const headers = new Headers(options.headers);
  headers.set("Content-Type", "application/json");
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const response = await fetch(`${API_BASE}${path}`, { ...options, headers });
  if (!response.ok) {
    let message = "Ein unbekannter Fehler ist aufgetreten.";
    try {
      const data = (await response.json()) as { detail?: string };
      if (data.detail) {
        message = data.detail;
      }
    } catch {
      // Ignore parsing errors and keep default message.
    }
    throw new Error(message);
  }

  if (response.status === 204) {
    return undefined as T;
  }
  return (await response.json()) as T;
}

export const api = {
  login(username: string, password: string) {
    return request<LoginResponse>("/auth/login", {
      method: "POST",
      body: JSON.stringify({ username, password }),
    });
  },
  me(token: string) {
    return request<User>("/auth/me", {}, token);
  },
  listUsers(token: string) {
    return request<User[]>("/users", {}, token);
  },
  listTickets(token: string, params: Record<string, string>) {
    const query = new URLSearchParams(params).toString();
    return request<TicketListItem[]>(`/tickets${query ? `?${query}` : ""}`, {}, token);
  },
  getTicket(token: string, ticketId: number) {
    return request<TicketDetail>(`/tickets/${ticketId}`, {}, token);
  },
  createTicket(token: string, payload: { title: string; description: string; department: string }) {
    return request<TicketDetail>("/tickets", {
      method: "POST",
      body: JSON.stringify(payload),
    }, token);
  },
  updateTicket(token: string, ticketId: number, payload: { title: string; description: string }) {
    return request<TicketDetail>(`/tickets/${ticketId}`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    }, token);
  },
  updatePriority(token: string, ticketId: number, priority: TicketPriority) {
    return request<TicketDetail>(`/tickets/${ticketId}/priority`, {
      method: "PATCH",
      body: JSON.stringify({ priority }),
    }, token);
  },
  assignTicket(token: string, ticketId: number, assignedToId: number) {
    return request<TicketDetail>(`/tickets/${ticketId}/assign`, {
      method: "PATCH",
      body: JSON.stringify({ assigned_to_id: assignedToId }),
    }, token);
  },
  updateStatus(token: string, ticketId: number, status: TicketStatus) {
    return request<TicketDetail>(`/tickets/${ticketId}/status`, {
      method: "PATCH",
      body: JSON.stringify({ status }),
    }, token);
  },
  addComment(token: string, ticketId: number, payload: { text: string; is_question: boolean }) {
    return request(`/tickets/${ticketId}/comments`, {
      method: "POST",
      body: JSON.stringify(payload),
    }, token);
  },
  addWorklog(token: string, ticketId: number, payload: { minutes: number; note: string }) {
    return request(`/tickets/${ticketId}/worklogs`, {
      method: "POST",
      body: JSON.stringify(payload),
    }, token);
  },
  getReportSummary(token: string) {
    return request<ReportSummary>("/reports/summary", {}, token);
  },
};
