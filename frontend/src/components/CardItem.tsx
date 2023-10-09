import { useState } from "react";
import { api, type Card } from "../api";

type Props = { card: Card };

export const CardItem = ({ card }: Props) => {
  const [isEditing, setIsEditing] = useState(false);
  const [title, setTitle] = useState(card.title);

  const save = async () => {
    setIsEditing(false);
    if (title.trim() && title !== card.title) await api.update(card.id, { title: title.trim() });
    else setTitle(card.title);
  };

  return (
    <article
      className="card"
      data-card={card.id}
      draggable={!isEditing}
      onDragStart={(e) => e.dataTransfer.setData("text/plain", String(card.id))}
    >
      {isEditing ? (
        <input
          autoFocus
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          onBlur={save}
          onKeyDown={(e) => e.key === "Enter" && save()}
        />
      ) : (
        <span onDoubleClick={() => setIsEditing(true)}>{card.title}</span>
      )}
      <button className="delete" aria-label="Delete card" onClick={() => api.remove(card.id)}>
        ×
      </button>
    </article>
  );
};
