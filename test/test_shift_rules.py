from datetime import datetime, timezone, timedelta


def create_user(client):
    response = client.post(
        "/users/",
        json={
            "name": "Ravi",
            "email": "ravi@gmail.com",
            "role": "employee"
        }
    )
    print("STATUS CODE:", response.status_code)
    print("RESPONSE:", response.text)

    assert response.status_code == 201, (
        f"User creation failed: {response.text}"
    )
    return response.json()["id"]

def test_start_shift(client, monkeypatch):
    user_id = create_user(client)

    start = datetime(
        2026, 12, 1, 9, 0,
        tzinfo=timezone.utc
    )

    monkeypatch.setattr(
        "app.services.shift_service.utc_now",
        lambda: start
    )

    response = client.post(
        "/shifts/start",
        json={"user_id": user_id}
    )

    assert response.status_code == 201
    assert response.json()["end_time"] is None


def test_end_shift_successfully(client, monkeypatch):
    user_id = create_user(client)

    start = datetime(2026, 12, 1, 9, 0, tzinfo=timezone.utc)
    end = datetime(2026, 12, 1, 17, 0, tzinfo=timezone.utc)

    times = iter([start, end])

    monkeypatch.setattr(
        "app.services.shift_service.utc_now",
        lambda: next(times)
    )

    client.post(
        "/shifts/start",
        json={"user_id": user_id}
    )

    response = client.post(
        "/shifts/end",
        json={"user_id": user_id}
    )

    assert response.status_code == 200
    assert response.json()["end_time"] is not None
    assert response.json()["is_flagged"] is False


def test_exactly_16_hours_not_flagged(client, monkeypatch):
    user_id = create_user(client)

    start = datetime(2026, 12, 1, 6, 0, tzinfo=timezone.utc)
    end = start + timedelta(hours=16)

    times = iter([start, end])

    monkeypatch.setattr(
        "app.services.shift_service.utc_now",
        lambda: next(times)
    )

    client.post("/shifts/start", json={"user_id": user_id})

    response = client.post(
        "/shifts/end",
        json={"user_id": user_id}
    )

    assert response.status_code == 200
    assert response.json()["is_flagged"] is False


def test_more_than_16_hours_flagged(client, monkeypatch):
    user_id = create_user(client)

    start = datetime(2026, 12, 1, 6, 0, tzinfo=timezone.utc)
    end = start + timedelta(hours=16, minutes=1)

    times = iter([start, end])

    monkeypatch.setattr(
        "app.services.shift_service.utc_now",
        lambda: next(times)
    )

    client.post("/shifts/start", json={"user_id": user_id})

    response = client.post(
        "/shifts/end",
        json={"user_id": user_id}
    )

    assert response.status_code == 200
    assert response.json()["is_flagged"] is True


def test_cross_midnight_shift(client, monkeypatch):
    user_id = create_user(client)

    start = datetime(2026, 12, 1, 22, 0, tzinfo=timezone.utc)
    end = datetime(2026, 12, 2, 6, 0, tzinfo=timezone.utc)

    times = iter([start, end])

    monkeypatch.setattr(
        "app.services.shift_service.utc_now",
        lambda: next(times)
    )

    client.post("/shifts/start", json={"user_id": user_id})

    response = client.post(
        "/shifts/end",
        json={"user_id": user_id}
    )

    assert response.status_code == 200
    assert response.json()["is_flagged"] is False