import { useState, type DragEvent, type FormEvent } from "react";
import { api, type ColumnId } from "../api";
import { selectColumn, useBoard } from "../store";
import { CardItem } from "./CardItem";

type Props = { id: ColumnId; title: string };

// Index among the other cards of the column, so the dragged card itself is not counted.
const dropIndex = (event: DragEvent<HTMLDivElement>, draggedId: number): number => {
  const items = Array.from(event.currentTarget.querySelectorAll<HTMLElement>("[data-card]")).filter(
    (item) => Number(item.dataset.card) !== draggedId,
  );
  const index = items.findIndex((item) => {
    const box = item.getBoundingClientRect();
    return event.clientY < box.top + box.height / 2;
  });
  return index === -1 ? items.length : index;
};

export const BoardColumn = ({ id, title }: Props) => {
  const allCards = useBoard((state) => state.cards);
  const moveLocally = useBoard((state) => state.moveLocally);
  const cards = selectColumn(allCards, id);
  const [newTitle, setNewTitle] = useState("");
  const [isOver, setIsOver] = useState(false);

  const onDrop = (event: DragEvent<HTMLDivElement>) => {
    event.preventDefault();
    setIsOver(false);
    const cardId = Number(event.dataTransfer.getData("text/plain"));
    if (!cardId) return;
    const position = dropIndex(event, cardId);
    moveLocally(cardId, id, position);
    api.move(cardId, id, position);
  };

  const addCard = async (event: FormEvent) => {
    event.preventDefault();
    if (!newTitle.trim()) return;
    await api.create(newTitle.trim(), id);
    setNewTitle("");
  };

  return (
    <section className={`column ${isOver ? "over" : ""}`}>
      <h2>
        {title} <span className="count">{cards.length}</span>
      </h2>
      <div
        className="cards"
        onDragOver={(e) => {
          e.preventDefault();
          setIsOver(true);
        }}
        onDragLeave={() => setIsOver(false)}
        onDrop={onDrop}
      >
        {cards.map((card) => (
          <CardItem key={card.id} card={card} />
        ))}
      </div>
      <form onSubmit={addCard}>
        <input placeholder="+ Add card" value={newTitle} onChange={(e) => setNewTitle(e.target.value)} />
      </form>
    </section>
  );
};
