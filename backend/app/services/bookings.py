"""Booking and cancellation rules."""
from datetime import datetime
from typing import Optional

from sqlalchemy import select, update
from sqlalchemy.orm import Session, joinedload

from ..database import utcnow
from ..errors import BadRequest, Conflict, Forbidden, NotFound
from ..models import Booking, Event, User
from .events import get_event


def book_tickets(db: Session, user: User, event_id: int, tickets: int, now: Optional[datetime] = None) -> Booking:
    now = now or utcnow()
    event = get_event(db, event_id)
    if tickets < 1:
        raise BadRequest("Number of tickets must be a whole number of at least 1")
    if event.starts_at <= now:
        raise BadRequest("This event has already started and cannot be booked")
    if tickets > event.seats_available:
        raise BadRequest(f"Only {event.seats_available} seat(s) available")

    # Conditional UPDATE keeps seats from going negative under concurrency.
    claimed = db.execute(
        update(Event)
        .where(Event.id == event_id, Event.seats_available >= tickets)
        .values(seats_available=Event.seats_available - tickets)
    )
    if claimed.rowcount == 0:
        db.rollback()
        raise Conflict("Seats were taken by another booking; please retry")

    booking = Booking(
        user_id=user.id,
        event_id=event_id,
        tickets=tickets,
        unit_price=event.ticket_price,
        total_price=round(event.ticket_price * tickets, 2),
        booked_at=now,
        status="confirmed",
    )
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking


def list_user_bookings(db: Session, user: User) -> list[Booking]:
    stmt = (
        select(Booking)
        .options(joinedload(Booking.event))
        .where(Booking.user_id == user.id)
        .order_by(Booking.booked_at.desc(), Booking.id.desc())
    )
    return list(db.scalars(stmt))


def cancel_booking(db: Session, user: User, booking_id: int, now: Optional[datetime] = None) -> Booking:
    now = now or utcnow()
    booking = db.get(Booking, booking_id)
    if booking is None:
        raise NotFound("Booking not found")
    if booking.user_id != user.id:
        raise Forbidden("You can only cancel your own bookings")
    if booking.status == "cancelled":
        raise Conflict("Booking is already cancelled")
    if booking.event.starts_at <= now:
        raise BadRequest("The event has already started; booking can no longer be cancelled")

    booking.status = "cancelled"
    db.execute(
        update(Event).where(Event.id == booking.event_id).values(seats_available=Event.seats_available + booking.tickets)
    )
    db.commit()
    db.refresh(booking)
    return booking
