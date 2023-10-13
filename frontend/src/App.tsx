import { COLUMNS } from "./api";
import { BoardColumn } from "./components/BoardColumn";
import { useBoard } from "./store";
import { useBoardSocket } from "./useBoardSocket";

export const App = () => {
  useBoardSocket();
  const online = useBoard((state) => state.online);
  const status = useBoard((state) => state.status);

  return (
    <main>
      <header className="topbar">
        <h1>Realtime Kanban</h1>
        <span className={`status ${status}`}>
          {status === "online" ? `${online} online` : status}
        </span>
      </header>
      <p className="hint">Open this page in two tabs: changes appear in both instantly.</p>
      <div className="board">
        {COLUMNS.map((column) => (
          <BoardColumn key={column.id} id={column.id} title={column.title} />
        ))}
      </div>
    </main>
  );
};
