export const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";
export const WS_URL = API_URL.replace(/^http/, "ws") + "/ws";

export const COLUMNS = [
  { id: "todo", title: "To do" },
  { id: "in_progress", title: "In progress" },
  { id: "done", title: "Done" },
] as const;

export type ColumnId = (typeof COLUMNS)[number]["id"];

export type Card = {
  id: number;
  title: string;
  description: string;
  column: ColumnId;
  position: number;
};

export type BoardEvent =
  | { type: "presence"; online: number }
  | { type: "cards_upserted"; cards: Card[]; deleted_id?: number };

const request = async <T>(path: string, init?: RequestInit): Promise<T> => {
  const response = await fetch(`${API_URL}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });
  if (!response.ok) throw new Error(`Request failed: ${response.status}`);
  return response.status === 204 ? (undefined as T) : response.json();
};

export const api = {
  list: () => request<Card[]>("/api/cards"),
  create: (title: string, column: ColumnId) =>
    request<Card>("/api/cards", { method: "POST", body: JSON.stringify({ title, column }) }),
  update: (id: number, data: Partial<Pick<Card, "title" | "description">>) =>
    request<Card>(`/api/cards/${id}`, { method: "PATCH", body: JSON.stringify(data) }),
  move: (id: number, column: ColumnId, position: number) =>
    request<Card[]>(`/api/cards/${id}/move`, { method: "POST", body: JSON.stringify({ column, position }) }),
  remove: (id: number) => request<void>(`/api/cards/${id}`, { method: "DELETE" }),
};
