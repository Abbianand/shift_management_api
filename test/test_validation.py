def test_invalid_email(client):
    response = client.post(
        "/users/",
        json={
            "name": "Ravi",
            "email": "wrong-email",
            "role": "employee"
        }
    )

    assert response.status_code == 422


def test_user_not_found(client):
    response = client.get("/users/999/shifts")

    assert response.status_code == 404


def test_invalid_pagination(client):
    response = client.get(
        "/users/1/shifts",
        params={"page": 0, "limit": 10}
    )

    assert response.status_code == 422


def test_invalid_date_range(client):
    response = client.get(
        "/users/1/summary",
        params={
            "from": "2026-12-10",
            "to": "2026-12-01"
        }
    )

    assert response.status_code == 400