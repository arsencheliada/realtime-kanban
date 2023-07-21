import os

from anyio.from_thread import run as run_async
from fastapi import Depends, FastAPI, HTTPException, WebSocket, WebSocketDisconnect, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from . import board
from .db import Base, engine, get_session
from .models import Card
from .realtime import manager
from .schemas import CardCreate, CardMove, CardOut, CardUpdate

Base.metadata.create_all(engine)

app = FastAPI(title="Realtime Kanban", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:5173").split(","),
    allow_methods=["*"],
    allow_headers=["*"],
)


def _dump(cards: list[Card]) -> list[dict]:
    return [CardOut.model_validate(card).model_dump(mode="json") for card in cards]


def _publish(event_type: str, cards: list[Card] | None = None, **extra) -> None:
    """Called from sync routes (thread pool), so hop back to the event loop to broadcast."""
    run_async(manager.broadcast, {"type": event_type, "cards": _dump(cards or []), **extra})


def _card_or_404(session: Session, card_id: int) -> Card:
    try:
        return board.get_card(session, card_id)
    except board.CardNotFoundError:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Card not found")


@app.get("/api/cards", response_model=list[CardOut])
def list_cards(session: Session = Depends(get_session)):
    return board.list_cards(session)


@app.post("/api/cards", response_model=CardOut, status_code=status.HTTP_201_CREATED)
def create_card(data: CardCreate, session: Session = Depends(get_session)):
    card = board.create_card(session, data)
    _publish("cards_upserted", [card])
    return card


@app.patch("/api/cards/{card_id}", response_model=CardOut)
def update_card(card_id: int, data: CardUpdate, session: Session = Depends(get_session)):
    _card_or_404(session, card_id)
    card = board.update_card(session, card_id, data)
    _publish("cards_upserted", [card])
    return card


@app.post("/api/cards/{card_id}/move", response_model=list[CardOut])
def move_card(card_id: int, data: CardMove, session: Session = Depends(get_session)):
    _card_or_404(session, card_id)
    changed = board.move_card(session, card_id, data)
    _publish("cards_upserted", changed)
    return changed


@app.delete("/api/cards/{card_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_card(card_id: int, session: Session = Depends(get_session)):
    _card_or_404(session, card_id)
    remaining = board.delete_card(session, card_id)
    _publish("cards_upserted", remaining, deleted_id=card_id)


@app.websocket("/ws")
async def board_events(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()  # clients only listen; keeps the socket open
    except WebSocketDisconnect:
        await manager.disconnect(websocket)
