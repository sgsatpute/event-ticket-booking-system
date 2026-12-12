"""Event management and search rules."""
from datetime import datetime
from typing import Optional

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..database import utcnow
from ..errors import BadRequest, Conflict, NotFound
from ..models import Event
from ..schemas import EventCreate, EventUpdate


def _norm_code(code: str) -> str:
    return code.strip().upper()


def _assert_code_free(db: Session, code: str, exclude_id: Optional[int] = None) -> None:
    existing = db.scalar(select(Event).where(Event.code == code))
    if existing is not None and existing.id != exclude_id:
        raise Conflict(f"Event code '{code}' already exists")


def get_event(db: Session, event_id: int) -> Event:
    event = db.get(Event, event_id)
    if event is None:
        raise NotFound("Event not found")
    return event


def create_event(db: Session, data: EventCreate) -> Event:
    code = _norm_code(data.code)
    _assert_code_free(db, code)
    event = Event(**{**data.model_dump(), "code": code})
    db.add(event)
    try:
        db.commit()
    except IntegrityError:  # lost a race with another writer
        db.rollback()
        raise Conflict(f"Event code '{code}' already exists")
    return event


def update_event(db: Session, event_id: int, data: EventUpdate) -> Event:
    event = get_event(db, event_id)
    changes = data.model_dump(exclude_unset=True, exclude_none=True)
    if "code" in changes:
        changes["code"] = _norm_code(changes["code"])
        _assert_code_free(db, changes["code"], exclude_id=event.id)
    for key, value in changes.items():
        setattr(event, key, value)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise Conflict("Event code already exists")
    return event


def delete_event(db: Session, event_id: int) -> None:
    db.delete(get_event(db, event_id))
    db.commit()


def add_seats(db: Session, event_id: int, seats: int) -> Event:
    if seats < 1:
        raise BadRequest("Seats to add must be a whole number of at least 1")
    get_event(db, event_id)
    # Atomic increment so concurrent bookings are not lost.
    db.query(Event).filter(Event.id == event_id).update({Event.seats_available: Event.seats_available + seats})
    db.commit()
    event = get_event(db, event_id)
    db.refresh(event)
    return event


def list_upcoming(
    db: Session,
    q: Optional[str] = None,
    venue: Optional[str] = None,
    category: Optional[str] = None,
    date_from: Optional[datetime] = None,
    date_to: Optional[datetime] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    now: Optional[datetime] = None,
) -> list[Event]:
    stmt = select(Event).where(Event.starts_at > (now or utcnow()))
    if q:
        stmt = stmt.where(Event.name.ilike(f"%{q}%"))
    if venue:
        stmt = stmt.where(Event.venue.ilike(f"%{venue}%"))
    if category:
        stmt = stmt.where(Event.category.ilike(category))
    if date_from:
        stmt = stmt.where(Event.starts_at >= date_from)
    if date_to:
        stmt = stmt.where(Event.starts_at <= date_to)
    if min_price is not None:
        stmt = stmt.where(Event.ticket_price >= min_price)
    if max_price is not None:
        stmt = stmt.where(Event.ticket_price <= max_price)
    return list(db.scalars(stmt.order_by(Event.starts_at)))
