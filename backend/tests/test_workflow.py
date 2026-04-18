from .conftest import login


def test_assignment_status_comments_and_time_tracking(client):
    meister_token = login(client, "meister")
    leiter_token = login(client, "leiter")
    mitarbeiter_token = login(client, "mitarbeiter")
    bereich_token = login(client, "bereich")
    elektro_token = login(client, "elektro")

    created = client.post(
        "/api/tickets",
        json={"title": "Werkbank verschweissen", "description": "Strebe an Werkbank 2 ist gebrochen", "department": "schlosserei"},
        headers={"Authorization": f"Bearer {meister_token}"},
    )
    assert created.status_code == 201
    ticket_id = created.json()["id"]

    forbidden_priority = client.patch(
        f"/api/tickets/{ticket_id}/priority",
        json={"priority": "hoch"},
        headers={"Authorization": f"Bearer {meister_token}"},
    )
    assert forbidden_priority.status_code == 403

    prioritized = client.patch(
        f"/api/tickets/{ticket_id}/priority",
        json={"priority": "hoch"},
        headers={"Authorization": f"Bearer {leiter_token}"},
    )
    assert prioritized.status_code == 200
    assert prioritized.json()["priority"] == "hoch"

    assigned = client.patch(
        f"/api/tickets/{ticket_id}/assign",
        json={"assigned_to_id": 3},
        headers={"Authorization": f"Bearer {leiter_token}"},
    )
    assert assigned.status_code == 200
    assert assigned.json()["status"] == "zugewiesen"
    assert assigned.json()["assigned_to"]["username"] == "mitarbeiter"

    employee_start = client.patch(
        f"/api/tickets/{ticket_id}/status",
        json={"status": "in_bearbeitung"},
        headers={"Authorization": f"Bearer {mitarbeiter_token}"},
    )
    assert employee_start.status_code == 200

    wrong_department_access = client.get(
        f"/api/tickets/{ticket_id}",
        headers={"Authorization": f"Bearer {elektro_token}"},
    )
    assert wrong_department_access.status_code == 404

    clarification = client.patch(
        f"/api/tickets/{ticket_id}/status",
        json={"status": "in_klaerung"},
        headers={"Authorization": f"Bearer {bereich_token}"},
    )
    assert clarification.status_code == 200
    assert clarification.json()["status"] == "in_klaerung"

    back_to_assigned = client.patch(
        f"/api/tickets/{ticket_id}/status",
        json={"status": "zugewiesen"},
        headers={"Authorization": f"Bearer {leiter_token}"},
    )
    assert back_to_assigned.status_code == 200

    comment = client.post(
        f"/api/tickets/{ticket_id}/comments",
        json={"text": "Material ist bestellt", "is_question": False},
        headers={"Authorization": f"Bearer {mitarbeiter_token}"},
    )
    assert comment.status_code == 201

    worklog = client.post(
        f"/api/tickets/{ticket_id}/worklogs",
        json={"minutes": 75, "note": "Nacharbeit und Schweisstest"},
        headers={"Authorization": f"Bearer {mitarbeiter_token}"},
    )
    assert worklog.status_code == 201

    done = client.patch(
        f"/api/tickets/{ticket_id}/status",
        json={"status": "erledigt"},
        headers={"Authorization": f"Bearer {mitarbeiter_token}"},
    )
    assert done.status_code == 200
    assert done.json()["closed_at"] is not None
    assert len(done.json()["history"]) >= 6

    area_view_after_done = client.get("/api/tickets", headers={"Authorization": f"Bearer {bereich_token}"})
    assert area_view_after_done.status_code == 200
    assert area_view_after_done.json() == []
