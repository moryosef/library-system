import uuid
from sqlalchemy.orm import Session
from src import models, schemas

class CardRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_one(self, **kwargs):
        """
        Get a single card by filter.
        """
        return self.db.query(models.Card).filter_by(**kwargs).first()

    def get_many(self, skip: int = 0, limit: int = 100, **kwargs):
        """
        Get multiple cards by filter with pagination.
        """
        return self.db.query(models.Card).filter_by(**kwargs).offset(skip).limit(limit).all()

    def create(self, card: schemas.CardCreate):
        """
        Create a new card.
        """
        db_card = models.Card(
            **card.model_dump(), card_uuid=str(uuid.uuid4())
        )
        self.db.add(db_card)
        self.db.commit()
        self.db.refresh(db_card)
        return db_card

    def delete(self, card_uuid: str):
        """
        Delete a card by UUID.
        """
        # שימוש במתודה הפנימית של המחלקה
        db_card = self.get_one(card_uuid=card_uuid)
        if db_card:
            self.db.delete(db_card)
            self.db.commit()
            return True
        return False
