from unittest.mock import MagicMock

from fastapi.testclient import TestClient

from src import models
from src.database import get_db
from src.routers.cards import get_card_repo
from src.main import app

client = TestClient(app)


# --- בדיקה 1: יצירת כרטיס שנכשלת בגלל כפילות ---
def test_create_card_duplicate_check():
    # 1. Arrange
    payload = {
        "first_name": "Test",
        "last_name": "User",
        "personal_id": "123456",
        "date_of_birth": "2000-01-01",
        "issue_date": "2023-01-01",
        "expiry_date": "2024-01-01",
    }

    # יצירת מוק ל-Repository
    mock_repo = MagicMock()
    # כשהראוטר יבדוק אם קיים, נחזיר אובייקט (כאילו קיים)
    mock_repo.get_one.return_value = models.Card()

    # דריסת התלות של ה-Repo
    app.dependency_overrides[get_card_repo] = lambda: mock_repo

    try:
        # 2. Act
        response = client.post("/cards/", json=payload)

        # 3. Assert
        assert response.status_code == 400
        assert response.json()["detail"] == "Card with this personal ID already exists"

    finally:
        app.dependency_overrides = {}


# --- בדיקה 2: מחיקת כרטיס בהצלחה ---
def test_delete_card_success():
    # 1. Arrange
    mock_repo = MagicMock()
    # הפונקציה delete תחזיר True
    mock_repo.delete.return_value = True

    # דריסת התלות
    app.dependency_overrides[get_card_repo] = lambda: mock_repo

    try:
        # 2. Act
        response = client.delete("/cards/some-uuid")

        # 3. Assert
        assert response.status_code == 200
        assert response.json() == {"detail": "Card deleted successfully"}
        
        # וידוא שקראו לפונקציה הנכונה ב-Repo
        mock_repo.delete.assert_called_once_with(card_uuid="some-uuid")

    finally:
        app.dependency_overrides = {}
