import type { Project, ProjectCreate, ProjectUpdate, Note, NoteCreate } from "@/types";

const API_BASE = "/api";

async function request<T>(url: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${url}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const error = await res.json().catch(() => ({ detail: "Ошибка сервера" }));
    throw new Error(error.detail || `HTTP ${res.status}`);
  }
  // For DELETE responses with no body
  if (res.status === 204 || res.headers.get("content-length") === "0") {
    return undefined as T;
  }
  return res.json();
}

export const api = {
  projects: {
    list: () => request<Project[]>("/projects/"),
    create: (data: ProjectCreate) =>
      request<Project>("/projects/", {
        method: "POST",
        body: JSON.stringify(data),
      }),
    update: (id: number, data: ProjectUpdate) =>
      request<Project>(`/projects/${id}`, {
        method: "PUT",
        body: JSON.stringify(data),
      }),
    delete: (id: number) =>
      request<void>(`/projects/${id}`, { method: "DELETE" }),
    selectToday: (id: number) =>
      request<{ selected: boolean }>(`/projects/${id}/select-today`, {
        method: "POST",
      }),
    selectedToday: () => request<Project[]>("/projects/selected-today"),
  },
  notes: {
    list: (projectId?: number) =>
      request<Note[]>(`/notes/${projectId ? `?project_id=${projectId}` : ""}`),
    create: (data: NoteCreate) =>
      request<Note>("/notes/", {
        method: "POST",
        body: JSON.stringify(data),
      }),
    update: (id: number, data: { content: string }) =>
      request<Note>(`/notes/${id}`, {
        method: "PUT",
        body: JSON.stringify(data),
      }),
    delete: (id: number) =>
      request<void>(`/notes/${id}`, { method: "DELETE" }),
  },
};
