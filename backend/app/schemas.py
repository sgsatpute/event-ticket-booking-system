"""Pydantic request/response models."""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field, StrictInt, field_validator


class RegisterIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)


class LoginIn(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    email: str
    role: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class EventBase(BaseModel):
    code: str = Field(min_length=1, max_length=40)
    name: str = Field(min_length=1, max_length=200)
    venue: str = Field(min_length=1, max_length=200)
    category: str = Field(min_length=1, max_length=50)
    starts_at: datetime
    ticket_price: float = Field(ge=0)
    seats_available: StrictInt = Field(ge=0)

    @field_validator("code", "name", "venue", "category")
    @classmethod
    def _strip(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("must not be blank")
        return v


class EventCreate(EventBase):
    pass


class EventUpdate(BaseModel):
    """Partial update; seats are changed through /add-seats and bookings only."""

    code: Optional[str] = Field(default=None, min_length=1, max_length=40)
    name: Optional[str] = Field(default=None, min_length=1, max_length=200)
    venue: Optional[str] = Field(default=None, min_length=1, max_length=200)
    category: Optional[str] = Field(default=None, min_length=1, max_length=50)
    starts_at: Optional[datetime] = None
    ticket_price: Optional[float] = Field(default=None, ge=0)


class EventOut(EventBase):
    model_config = ConfigDict(from_attributes=True)
    id: int


class BookIn(BaseModel):
    tickets: StrictInt


class AddSeatsIn(BaseModel):
    seats: StrictInt


class BookingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    user_id: int
    event_id: int
    tickets: int
    unit_price: float
    total_price: float
    booked_at: datetime
    status: str
    event: EventOut
