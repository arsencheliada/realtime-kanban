# Realtime Kanban

A Kanban board where every change (new card, edit, drag-and-drop, delete) shows up instantly for everyone who has the board open.

**Stack:** FastAPI · WebSockets · SQLAlchemy 2 · PostgreSQL (SQLite for local dev and tests) · React 19 + TypeScript · Zustand · Docker Compose · pytest

## Features

- Three columns: To do, In progress, Done
- Add cards, rename with a double click, delete
- Drag-and-drop between and inside columns (native HTML5 DnD, no library)
- Live sync over WebSocket: open two tabs and watch them update together
- "N online" counter and auto-reconnect with full resync after a dropped connection
- Optimistic UI on drag: the card moves immediately, the server event confirms the final order

## Run with Docker

```bash
docker compose up --build
```

- Frontend: http://localhost:5173
- API + Swagger: http://localhost:8000/docs

## Run locally

```bash
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload

cd frontend        # second terminal
npm install
npm run dev
```

## Tests

```bash
cd backend
pytest
```

Covers ordering rules (append, reorder, move between columns, clamping, gap closing after delete), validation, 404s, and a WebSocket test with two clients receiving the same events.

## API

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/api/cards` | All cards |
| `POST` | `/api/cards` | Create: `{ "title", "description"?, "column"? }` |
| `PATCH` | `/api/cards/{id}` | Edit title / description |
| `POST` | `/api/cards/{id}/move` | Move: `{ "column", "position" }` |
| `DELETE` | `/api/cards/{id}` | Delete |
| `WS` | `/ws` | Board events |

WebSocket events:

```json
{ "type": "presence", "online": 2 }
{ "type": "cards_upserted", "cards": [ ...changed cards... ], "deleted_id": 5 }
```

## Design notes

- Positions inside a column are always `0..n-1` with no gaps. A move only sends the cards whose position changed, not the whole board.
- REST handles writes, the WebSocket only pushes events. That keeps validation and errors in ordinary HTTP and makes the socket protocol tiny.
- Routes are sync (SQLAlchemy sync session in FastAPI's thread pool) and hand the broadcast back to the event loop with `anyio.from_thread.run`.
- After every (re)connect the client reloads the board, so events missed while offline are never lost.
- Board logic is in `board.py` and has no FastAPI imports, so it is tested through the API but could be reused anywhere.

## Author

Arsen Cheliada
