from unittest.mock import MagicMock

import pytest
from sqlalchemy.orm import Session

from src import models, schemas
from src.crud import CardRepository


@pytest.fixture
def mock_db():
    return MagicMock(spec=Session)


@pytest.fixture
def card_repo(mock_db):
    # יצירת מופע של ה-Repository עם ה-DB המזויף
    return CardRepository(mock_db)


def test_create_card_calls_db_add(card_repo, mock_db):
    # Arrange
    card_data = schemas.CardCreate(
        first_name="Unit",
        last_name="Test",
        personal_id="999999",
        date_of_birth="2000-01-01",
        issue_date="2023-01-01",
        expiry_date="2024-01-01",
    )

    # Act
    result = card_repo.create(card=card_data)

    # Assert
    mock_db.add.assert_called_once()
    mock_db.commit.assert_called_once()
    mock_db.refresh.assert_called_once()
    
    assert result.first_name == "Unit"
    assert result.card_uuid is not None


def test_get_card_by_filter(card_repo, mock_db):
    # Arrange
    fake_uuid = "some-uuid"
    mock_card = models.Card(card_uuid=fake_uuid, first_name="Found")
    mock_db.query.return_value.filter_by.return_value.first.return_value = mock_card

    # Act
    result = card_repo.get_one(card_uuid=fake_uuid)

    # Assert
    assert result == mock_card
    mock_db.query.assert_called_with(models.Card)
    mock_db.query.return_value.filter_by.assert_called_with(card_uuid=fake_uuid)
