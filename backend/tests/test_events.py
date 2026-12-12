from datetime import timedelta

from app.database import utcnow
from tests.conftest import event_payload


def test_admin_creates_event(client, admin):
    res = client.post("/api/events", json=event_payload(), headers=admin)
    assert res.status_code == 201
    assert res.json()["code"] == "CON-001" and res.json()["id"]


def test_non_admin_cannot_create_update_delete_or_add_seats(client, user, make_event):
    ev = make_event()
    assert client.post("/api/events", json=event_payload(code="X"), headers=user).status_code == 403
    assert client.put(f"/api/events/{ev['id']}", json={"name": "N"}, headers=user).status_code == 403
    assert client.delete(f"/api/events/{ev['id']}", headers=user).status_code == 403
    assert client.post(f"/api/events/{ev['id']}/add-seats", json={"seats": 5}, headers=user).status_code == 403


def test_duplicate_event_code_rejected_on_create(client, admin, make_event):
    make_event()
    res = client.post("/api/events", json=event_payload(code="con-001"), headers=admin)  # case-insensitive
    assert res.status_code == 409 and "already exists" in res.json()["detail"]


def test_duplicate_event_code_rejected_on_update(client, admin, make_event):
    make_event(code="A-1")
    second = make_event(code="B-2")
    res = client.put(f"/api/events/{second['id']}", json={"code": "A-1"}, headers=admin)
    assert res.status_code == 409


def test_update_keeps_own_code_and_changes_fields(client, admin, make_event):
    ev = make_event()
    res = client.put(f"/api/events/{ev['id']}", json={"code": "CON-001", "name": "Renamed", "ticket_price": 650}, headers=admin)
    assert res.status_code == 200 and res.json()["name"] == "Renamed" and res.json()["ticket_price"] == 650


def test_update_and_delete_missing_event_404(client, admin):
    assert client.put("/api/events/999", json={"name": "x"}, headers=admin).status_code == 404
    assert client.delete("/api/events/999", headers=admin).status_code == 404


def test_delete_event(client, admin, user, make_event):
    ev = make_event()
    assert client.delete(f"/api/events/{ev['id']}", headers=admin).status_code == 204
    assert client.get("/api/events", headers=user).json() == []


def test_list_shows_only_upcoming_sorted(client, user, make_event):
    make_event(code="PAST", starts_at=(utcnow() - timedelta(days=1)).isoformat())
    make_event(code="LATER", starts_at=(utcnow() + timedelta(days=9)).isoformat())
    make_event(code="SOON", starts_at=(utcnow() + timedelta(days=2)).isoformat())
    codes = [e["code"] for e in client.get("/api/events", headers=user).json()]
    assert codes == ["SOON", "LATER"]


def test_add_seats(client, admin, make_event):
    ev = make_event(seats_available=5)
    res = client.post(f"/api/events/{ev['id']}/add-seats", json={"seats": 50}, headers=admin)
    assert res.status_code == 200 and res.json()["seats_available"] == 55


def test_add_seats_rejects_invalid_amounts(client, admin, make_event):
    ev = make_event(seats_available=5)
    for bad in (0, -3, 1.5):
        res = client.post(f"/api/events/{ev['id']}/add-seats", json={"seats": bad}, headers=admin)
        assert res.status_code in (400, 422)
    assert client.get("/api/events", headers=admin).json()[0]["seats_available"] == 5


def test_search_filters(client, user, make_event):
    make_event(code="1", name="Rock Fest", venue="Arena", category="concert", ticket_price=1000)
    make_event(code="2", name="Dev Summit", venue="Expo Centre", category="conference", ticket_price=300)
    make_event(code="3", name="Derby", venue="Arena", category="sports", ticket_price=150,
               starts_at=(utcnow() + timedelta(days=30)).isoformat())

    def codes(**params):
        return sorted(e["code"] for e in client.get("/api/events/search", params=params, headers=user).json())

    assert codes(q="rock") == ["1"]
    assert codes(venue="arena") == ["1", "3"]
    assert codes(category="conference") == ["2"]
    assert codes(min_price=200, max_price=500) == ["2"]
    assert codes(max_price=200) == ["3"]
    assert codes(date_from=(utcnow() + timedelta(days=20)).isoformat()) == ["3"]
    assert codes(date_to=(utcnow() + timedelta(days=10)).isoformat()) == ["1", "2"]
    assert codes(q="rock", venue="expo") == []


def test_event_routes_need_valid_token(client):
    assert client.get("/api/events").status_code == 401
    assert client.get("/api/events", headers={"Authorization": "Bearer junk"}).status_code == 401
