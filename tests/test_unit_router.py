from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from src import models
from src.database import get_db
from src.main import app

client = TestClient(app)


# --- בדיקה 1: יצירת כרטיס שנכשלת בגלל כפילות ---
# אנחנו בודקים את הלוגיקה של ה-Router עצמו (ה-if existing_card)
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

    # יצירת מוק ל-Session של ה-DB
    mock_session = MagicMock()

    # כשהראוטר יריץ את השאילתה: db.query(...).filter(...).first()
    # אנחנו גורמים לו להחזיר אובייקט ריק (ולא None) - כלומר "מצאתי כרטיס קיים"
    mock_session.query.return_value.filter.return_value.first.return_value = (
        models.Card()
    )

    # דריסת התלות: בכל מקום שכתוב Depends(get_db), תשתמש במוק שלנו
    app.dependency_overrides[get_db] = lambda: mock_session

    try:
        # 2. Act
        response = client.post("/cards/", json=payload)

        # 3. Assert
        assert response.status_code == 400
        assert response.json()["detail"] == "Card with this personal ID already exists"

    finally:
        # חובה לנקות את הדריסה בסוף הטסט כדי לא להשפיע על טסטים אחרים
        app.dependency_overrides = {}


# --- בדיקה 2: מחיקת כרטיס בהצלחה ---
# כאן אנחנו בודקים שהראוטר מחזיר 200 אם ה-Service החזיר True
# אנחנו משתמשים ב-patch כדי לנטרל את שכבת ה-CRUD
@patch("src.routers.cards.crud")
def test_delete_card_success(mock_crud):
    # 1. Arrange
    # אנחנו אומרים למוק של ה-CRUD: הפונקציה delete_card תחזיר תמיד True
    mock_crud.delete_card.return_value = True

    # עדיין צריך לספק DB כלשהו כי הראוטר דורש אותו בחתימה של הפונקציה
