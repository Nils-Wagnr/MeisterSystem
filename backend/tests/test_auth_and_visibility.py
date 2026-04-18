from .conftest import login


def test_login_success_and_failure(client):
    ok = client.post("/api/auth/login", json={"username": "meister", "password": "pass123"})
    assert ok.status_code == 200
    assert ok.json()["user"]["role"] == "meister"

    failed = client.post("/api/auth/login", json={"username": "meister", "password": "wrong"})
    assert failed.status_code == 401


def test_meister_can_create_and_only_sees_own_tickets(client):
    meister_token = login(client, "meister")
    leiter_token = login(client, "leiter")

    created = client.post(
        "/api/tickets",
        json={"title": "Defektes Schloss", "description": "Bitte Schloss austauschen", "department": "schlosserei"},
        headers={"Authorization": f"Bearer {meister_token}"},
    )
    assert created.status_code == 201

    listing = client.get("/api/tickets", headers={"Authorization": f"Bearer {meister_token}"})
    assert listing.status_code == 200
    assert len(listing.json()) == 1

    manager_listing = client.get("/api/tickets", headers={"Authorization": f"Bearer {leiter_token}"})
    assert manager_listing.status_code == 200
    assert len(manager_listing.json()) == 1
