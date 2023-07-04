"""Board operations. Positions inside a column are always 0..n-1 without gaps."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .models import Card, Column
from .schemas import CardCreate, CardMove, CardUpdate


class CardNotFoundError(Exception):
    pass


def _column_cards(session: Session, column: Column) -> list[Card]:
    return list(session.scalars(select(Card).where(Card.column == column).order_by(Card.position, Card.id)))


def _renumber(cards: list[Card]) -> None:
    for index, card in enumerate(cards):
        card.position = index


def get_card(session: Session, card_id: int) -> Card:
    card = session.get(Card, card_id)
    if card is None:
        raise CardNotFoundError(card_id)
    return card


def list_cards(session: Session) -> list[Card]:
    return list(session.scalars(select(Card).order_by(Card.column, Card.position)))


def create_card(session: Session, data: CardCreate) -> Card:
    count = session.scalar(select(func.count(Card.id)).where(Card.column == data.column)) or 0
    card = Card(title=data.title, description=data.description, column=data.column, position=count)
    session.add(card)
    session.commit()
    return card


def update_card(session: Session, card_id: int, data: CardUpdate) -> Card:
    card = get_card(session, card_id)
    for field, value in data.model_dump(exclude_none=True).items():
        setattr(card, field, value)
    session.commit()
    return card


def move_card(session: Session, card_id: int, data: CardMove) -> list[Card]:
    """Moves a card and returns every card whose column or position changed."""
    card = get_card(session, card_id)
    source = [c for c in _column_cards(session, card.column) if c.id != card.id]
    target = source if data.column == card.column else _column_cards(session, data.column)

    card.column = data.column
    target.insert(min(data.position, len(target)), card)
    _renumber(source)
    _renumber(target)
    session.commit()
    return source if source is target else source + target


def delete_card(session: Session, card_id: int) -> list[Card]:
    """Deletes a card and returns the remaining cards of its column with new positions."""
    card = get_card(session, card_id)
    column = card.column
    session.delete(card)
    session.flush()
    remaining = _column_cards(session, column)
    _renumber(remaining)
    session.commit()
    return remaining
