def test_create_user(client):
    response = client.post(
        "/users/",
        json={
            "name": "Ravi",
            "email": "ravi@gmail.com",
            "role": "employee"
        }
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Ravi"
    assert response.json()["email"] == "ravi@gmail.com"


def test_list_users(client):
    # First create a user
    client.post(
        "/users/",
        json={
            "name": "Ravi",
            "email": "ravi@gmail.com",
            "role": "employee"
        }
    )

    # Then get the user list
    response = client.get("/users/")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["name"] == "Ravi"