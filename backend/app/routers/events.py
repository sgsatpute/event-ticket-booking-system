from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import admin_user, current_user
from ..models import User
from ..schemas import AddSeatsIn, BookIn, BookingOut, EventCreate, EventOut, EventUpdate
from ..services import bookings as booking_service
from ..services import events as event_service

router = APIRouter(prefix="/api/events", tags=["events"], dependencies=[Depends(current_user)])


@router.post("", response_model=EventOut, status_code=status.HTTP_201_CREATED, dependencies=[Depends(admin_user)])
def create_event(body: EventCreate, db: Session = Depends(get_db)):
    return event_service.create_event(db, body)


@router.get("", response_model=list[EventOut])
def list_events(db: Session = Depends(get_db)):
    return event_service.list_upcoming(db)


# NOTE: declared before "/{event_id}" routes so "search" is not parsed as an id.
@router.get("/search", response_model=list[EventOut])
def search_events(
    q: Optional[str] = None,
    venue: Optional[str] = None,
    category: Optional[str] = None,
    date_from: Optional[datetime] = None,
    date_to: Optional[datetime] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    db: Session = Depends(get_db),
):
    return event_service.list_upcoming(db, q, venue, category, date_from, date_to, min_price, max_price)


@router.put("/{event_id}", response_model=EventOut, dependencies=[Depends(admin_user)])
def update_event(event_id: int, body: EventUpdate, db: Session = Depends(get_db)):
    return event_service.update_event(db, event_id, body)


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(admin_user)])
def delete_event(event_id: int, db: Session = Depends(get_db)):
    event_service.delete_event(db, event_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{event_id}/add-seats", response_model=EventOut, dependencies=[Depends(admin_user)])
def add_seats(event_id: int, body: AddSeatsIn, db: Session = Depends(get_db)):
    return event_service.add_seats(db, event_id, body.seats)


@router.post("/{event_id}/book", response_model=BookingOut, status_code=status.HTTP_201_CREATED)
def book(event_id: int, body: BookIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    return booking_service.book_tickets(db, user, event_id, body.tickets)
