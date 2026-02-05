from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from src import schemas
from src.crud import CardRepository
from src.database import get_db

router = APIRouter(prefix="/cards", tags=["cards"])


# Dependency Injection for the Repository
def get_card_repo(db: Session = Depends(get_db)) -> CardRepository:
    return CardRepository(db)


@router.post("/", response_model=schemas.CardResponse)
def create_card(
    card: schemas.CardCreate, 
    repo: CardRepository = Depends(get_card_repo)
):
    # הראוטר עובד מול ה-Repo ולא מעביר db ידנית
    existing_card = repo.get_one(personal_id=card.personal_id)
    if existing_card:
        raise HTTPException(
            status_code=400, detail="Card with this personal ID already exists"
        )
    return repo.create(card=card)


@router.get("/", response_model=List[schemas.CardResponse])
def read_cards(
    skip: int = 0, 
    limit: int = 100, 
    repo: CardRepository = Depends(get_card_repo)
):
    return repo.get_many(skip=skip, limit=limit)


@router.get("/{card_uuid}", response_model=schemas.CardResponse)
def read_card(
    card_uuid: str, 
    repo: CardRepository = Depends(get_card_repo)
):
    db_card = repo.get_one(card_uuid=card_uuid)
    if db_card is None:
        raise HTTPException(status_code=404, detail="Card not found")
    return db_card


@router.delete("/{card_uuid}")
def delete_card(
    card_uuid: str, 
    repo: CardRepository = Depends(get_card_repo)
):
    success = repo.delete(card_uuid=card_uuid)
    if not success:
        raise HTTPException(status_code=404, detail="Card not found")
    return {"detail": "Card deleted successfully"}
