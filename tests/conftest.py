# tests/conftest.py
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from src.database import Base, get_db
from src.main import app

# 1. יצירת DB בזיכרון (In-Memory) שמתאפס בכל ריצה
TEST_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,  # חשוב עבור SQLite בזיכרון
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


# 2. פיקסטר שמכין את ה-DB לפני כל טסט ומנקה אחריו
@pytest.fixture(scope="function")
def db_session():
    # יצירת הטבלאות
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    yield session
    # ניקוי אחרי הטסט
    session.close()
    Base.metadata.drop_all(bind=engine)


# 3. פיקסטר שמחליף את ה-Dependency של ה-DB ב-Main App
# זה המקביל ל-Mocking של ה-Service ב-.NET
@pytest.fixture(scope="function")
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            db_session.close()

    # דריסת התלות המקורית עם ה-DB של הטסטים
    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    # ניקוי הדריסה כדי לא להשפיע על טסטים אחרים
    app.dependency_overrides.clear()
