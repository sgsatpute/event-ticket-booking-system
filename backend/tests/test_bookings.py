from datetime import timedelta

import pytest

from app.database import utcnow
from app.models import Event


def seats(client, headers, event_id):
    return next(e for e in client.get("/api/events", headers=headers).json() if e["id"] == event_id)["seats_available"]


def test_booking_reduces_seats_and_stores_record(client, user, make_event):
    ev = make_event(ticket_price=250, seats_available=10)
    res = client.post(f"/api/events/{ev['id']}/book", json={"tickets": 3}, headers=user)
    assert res.status_code == 201
    body = res.json()
    assert body["tickets"] == 3 and body["total_price"] == 750 and body["unit_price"] == 250
    assert body["status"] == "confirmed" and body["booked_at"] and body["event"]["id"] == ev["id"]
    assert seats(client, user, ev["id"]) == 7


@pytest.mark.parametrize("tickets", [0, -1, 1.5, "2", None])
def test_invalid_ticket_counts_rejected_and_seats_unchanged(client, user, make_event, tickets):
    ev = make_event(seats_available=10)
    res = client.post(f"/api/events/{ev['id']}/book", json={"tickets": tickets}, headers=user)
    assert res.status_code in (400, 422)
    assert seats(client, user, ev["id"]) == 10


def test_cannot_book_more_than_available(client, user, make_event):
    ev = make_event(seats_available=2)
    res = client.post(f"/api/events/{ev['id']}/book", json={"tickets": 3}, headers=user)
    assert res.status_code == 400 and "2 seat" in res.json()["detail"]
    assert seats(client, user, ev["id"]) == 2


def test_can_book_exactly_remaining_seats_then_sold_out(client, user, other_user, make_event):
    ev = make_event(seats_available=2)
    assert client.post(f"/api/events/{ev['id']}/book", json={"tickets": 2}, headers=user).status_code == 201
    assert client.post(f"/api/events/{ev['id']}/book", json={"tickets": 1}, headers=other_user).status_code == 400


def test_cannot_book_past_event(client, user, make_event):
    ev = make_event(starts_at=(utcnow() - timedelta(hours=1)).isoformat())
    res = client.post(f"/api/events/{ev['id']}/book", json={"tickets": 1}, headers=user)
    assert res.status_code == 400 and "already started" in res.json()["detail"]


def test_book_missing_event_404(client, user):
    assert client.post("/api/events/999/book", json={"tickets": 1}, headers=user).status_code == 404


def test_price_is_locked_at_booking_time(client, admin, user, make_event):
    ev = make_event(ticket_price=100)
    client.post(f"/api/events/{ev['id']}/book", json={"tickets": 2}, headers=user)
    client.put(f"/api/events/{ev['id']}", json={"ticket_price": 999}, headers=admin)
    booking = client.get("/api/bookings/me", headers=user).json()[0]
    assert booking["total_price"] == 200


def test_my_bookings_lists_only_own(client, user, other_user, make_event):
    ev = make_event()
    client.post(f"/api/events/{ev['id']}/book", json={"tickets": 1}, headers=user)
    client.post(f"/api/events/{ev['id']}/book", json={"tickets": 2}, headers=other_user)
    mine = client.get("/api/bookings/me", headers=user).json()
    assert len(mine) == 1 and mine[0]["tickets"] == 1


def test_cancel_returns_seats_and_marks_cancelled(client, user, make_event):
    ev = make_event(seats_available=10)
    booking = client.post(f"/api/events/{ev['id']}/book", json={"tickets": 4}, headers=user).json()
    res = client.post(f"/api/bookings/{booking['id']}/cancel", headers=user)
    assert res.status_code == 200 and res.json()["status"] == "cancelled"
    assert seats(client, user, ev["id"]) == 10


def test_cannot_cancel_twice(client, user, make_event):
    ev = make_event(seats_available=10)
    booking = client.post(f"/api/events/{ev['id']}/book", json={"tickets": 4}, headers=user).json()
    client.post(f"/api/bookings/{booking['id']}/cancel", headers=user)
    assert client.post(f"/api/bookings/{booking['id']}/cancel", headers=user).status_code == 409
    assert seats(client, user, ev["id"]) == 10  # not double-refunded


def test_only_owner_can_cancel(client, user, other_user, admin, make_event):
    ev = make_event(seats_available=10)
    booking = client.post(f"/api/events/{ev['id']}/book", json={"tickets": 2}, headers=user).json()
    assert client.post(f"/api/bookings/{booking['id']}/cancel", headers=other_user).status_code == 403
    assert client.post(f"/api/bookings/{booking['id']}/cancel", headers=admin).status_code == 403
    assert seats(client, user, ev["id"]) == 8


def test_cancel_missing_booking_404(client, user):
    assert client.post("/api/bookings/999/cancel", headers=user).status_code == 404


def test_cannot_cancel_after_event_started(client, user, session_factory, make_event):
    ev = make_event(seats_available=10)
    booking = client.post(f"/api/events/{ev['id']}/book", json={"tickets": 2}, headers=user).json()
    with session_factory() as db:  # time travel: the event has now started
        db.get(Event, ev["id"]).starts_at = utcnow() - timedelta(minutes=1)
        db.commit()
    res = client.post(f"/api/bookings/{booking['id']}/cancel", headers=user)
    assert res.status_code == 400 and "already started" in res.json()["detail"]
    with session_factory() as db:
        assert db.get(Event, ev["id"]).seats_available == 8


def test_my_bookings_requires_token(client):
    assert client.get("/api/bookings/me").status_code == 401
