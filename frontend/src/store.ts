import { create } from "zustand";
import type { BoardEvent, Card, ColumnId } from "./api";

type ConnectionStatus = "connecting" | "online" | "offline";

type BoardState = {
  cards: Record<number, Card>;
  online: number;
  status: ConnectionStatus;
  setCards: (cards: Card[]) => void;
  applyEvent: (event: BoardEvent) => void;
  moveLocally: (id: number, column: ColumnId, position: number) => void;
  setStatus: (status: ConnectionStatus) => void;
};

const byId = (cards: Card[]): Record<number, Card> =>
  Object.fromEntries(cards.map((card) => [card.id, card]));

const renumber = (cards: Card[]): Card[] => cards.map((card, position) => ({ ...card, position }));

export const useBoard = create<BoardState>((set) => ({
  cards: {},
  online: 0,
  status: "connecting",
  setCards: (cards) => set({ cards: byId(cards) }),
  setStatus: (status) => set({ status }),
  applyEvent: (event) =>
    set((state) => {
      if (event.type === "presence") return { online: event.online };
      const cards = { ...state.cards, ...byId(event.cards) };
      if (event.deleted_id !== undefined) delete cards[event.deleted_id];
      return { cards };
    }),
  // Optimistic update so drag-and-drop feels instant; the server event then confirms positions.
  moveLocally: (id, column, position) =>
    set((state) => {
      const card = state.cards[id];
      if (!card) return {};
      const others = Object.values(state.cards).filter((c) => c.id !== id);
      const sorted = (col: ColumnId) =>
        others.filter((c) => c.column === col).sort((a, b) => a.position - b.position);
      const source = sorted(card.column);
      if (card.column === column) {
        source.splice(Math.min(position, source.length), 0, card);
        return { cards: { ...state.cards, ...byId(renumber(source)) } };
      }
      const target = sorted(column);
      target.splice(Math.min(position, target.length), 0, { ...card, column });
      return { cards: { ...state.cards, ...byId([...renumber(source), ...renumber(target)]) } };
    }),
}));

export const selectColumn = (cards: Record<number, Card>, column: ColumnId) =>
  Object.values(cards)
    .filter((card) => card.column === column)
    .sort((a, b) => a.position - b.position);
