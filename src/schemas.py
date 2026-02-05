from datetime import date

from pydantic import BaseModel, ConfigDict


class CardBase(BaseModel):
    first_name: str
    last_name: str
    personal_id: str
    date_of_birth: date
    issue_date: date
    expiry_date: date


class CardCreate(CardBase):
    pass


class CardResponse(CardBase):
    id: int
    card_uuid: str

    model_config = ConfigDict(from_attributes=True)
