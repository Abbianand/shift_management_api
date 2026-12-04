from datetime import datetime, timezone


def create_user(client):
    response = client.post(
        "/users/",
        json={
            "name": "Ravi",
            "email": "ravi@gmail.com",
            "role": "employee"
        }
    )
    return response.json()["id"]


def test_history_date_filter_and_pagination(client, monkeypatch):
    user_id = create_user(client)

    times = iter([
        datetime(2026, 12, 1, 9, 0, tzinfo=timezone.utc),
        datetime(2026, 12, 1, 17, 0, tzinfo=timezone.utc),

        datetime(2026, 12, 2, 9, 0, tzinfo=timezone.utc),
        datetime(2026, 12, 2, 17, 0, tzinfo=timezone.utc),

        datetime(2026, 12, 3, 9, 0, tzinfo=timezone.utc),
        datetime(2026, 12, 3, 17, 0, tzinfo=timezone.utc),
    ])

    monkeypatch.setattr(
        "app.services.shift_service.utc_now",
        lambda: next(times)
    )

    for _ in range(3):
        client.post("/shifts/start", json={"user_id": user_id})
        client.post("/shifts/end", json={"user_id": user_id})

    response = client.get(
        f"/users/{user_id}/shifts",
        params={
            "from": "2026-12-02",
            "to": "2026-12-03",
            "page": 1,
            "limit": 1
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 2
    assert data["page"] == 1
    assert data["limit"] == 1
    assert len(data["shifts"]) == 1


def test_summary_calculation_and_excludes_active_shift(
    client, monkeypatch
):
    user_id = create_user(client)

    times = iter([
        datetime(2026, 12, 1, 22, 0, tzinfo=timezone.utc),
        datetime(2026, 12, 2, 6, 0, tzinfo=timezone.utc),

        datetime(2026, 12, 2, 9, 0, tzinfo=timezone.utc),
        datetime(2026, 12, 2, 15, 0, tzinfo=timezone.utc),

        datetime(2026, 12, 3, 9, 0, tzinfo=timezone.utc),
    ])

    monkeypatch.setattr(
        "app.services.shift_service.utc_now",
        lambda: next(times)
    )

    # First completed shift: 8 hours
    client.post("/shifts/start", json={"user_id": user_id})
    client.post("/shifts/end", json={"user_id": user_id})

    # Second completed shift: 6 hours
    client.post("/shifts/start", json={"user_id": user_id})
    client.post("/shifts/end", json={"user_id": user_id})

    # Third shift is still active
    client.post("/shifts/start", json={"user_id": user_id})

    response = client.get(
        f"/users/{user_id}/summary",
        params={
            "from": "2026-12-01",
            "to": "2026-12-03"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_shifts"] == 2
    assert data["total_hours"] == 14.0
    assert data["average_shift_hours"] == 7.0