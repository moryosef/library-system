# tests/test_integration.py


def test_create_and_read_card(client):
    # 1. Arrange & Act - יצירת כרטיס
    payload = {
        "first_name": "Israel",
        "last_name": "Israeli",
        "personal_id": "123456789",
        "date_of_birth": "1990-01-01",
        "issue_date": "2023-01-01",
        "expiry_date": "2030-01-01",
    }

    response = client.post("/cards/", json=payload)

    # 2. Assert - בדיקת היצירה
    assert response.status_code == 200
    data = response.json()
    assert data["first_name"] == "Israel"
    assert "card_uuid" in data

    card_uuid = data["card_uuid"]

    # 3. Act & Assert - קריאה של הכרטיס שנוצר
    get_response = client.get(f"/cards/{card_uuid}")
    assert get_response.status_code == 200
    assert get_response.json()["personal_id"] == "123456789"


def test_create_duplicate_card_fails(client):
    payload = {
        "first_name": "Duplicate",
        "last_name": "User",
        "personal_id": "999999999",
        "date_of_birth": "1990-01-01",
        "issue_date": "2023-01-01",
        "expiry_date": "2030-01-01",
    }

    # יצירה ראשונה - תקינה
    client.post("/cards/", json=payload)

    # יצירה שנייה - אמורה להיכשל (400)
    response = client.post("/cards/", json=payload)
    assert response.status_code == 400
    assert response.json()["detail"] == "Card with this personal ID already exists"
