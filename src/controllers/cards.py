from typing import List
from fastapi import HTTPException
from src import schemas
from src.crud import CardRepository

class CardController:
    def __init__(self, repo: CardRepository):
        self.repo = repo

    def create_card(self, card: schemas.CardCreate) -> schemas.CardResponse:
        existing_card = self.repo.get_one(personal_id=card.personal_id)
        if existing_card:
            raise HTTPException(
                status_code=400, detail="Card with this personal ID already exists"
            )
        return self.repo.create(card=card)

    def get_cards(self, skip: int = 0, limit: int = 100) -> List[schemas.CardResponse]:
        return self.repo.get_many(skip=skip, limit=limit)

    def get_card(self, card_uuid: str) -> schemas.CardResponse:
        db_card = self.repo.get_one(card_uuid=card_uuid)
        if db_card is None:
            raise HTTPException(status_code=404, detail="Card not found")
        return db_card

    def delete_card(self, card_uuid: str):
        success = self.repo.delete(card_uuid=card_uuid)
        if not success:
            raise HTTPException(status_code=404, detail="Card not found")
        return {"detail": "Card deleted successfully"}
