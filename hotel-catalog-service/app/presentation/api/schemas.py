from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from datetime import date, datetime

class HotelCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: str = Field(min_length=1)
    address: str = Field(min_length=1, max_length=500)
    city: str = Field(min_length=1, max_length=100)
    country: str = Field(min_length=1, max_length=100)
    star_rating: int = Field(ge=1, le=5)


class HotelUpdate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: str = Field(min_length=1)
    address: str = Field(min_length=1, max_length=500)
    city: str = Field(min_length=1, max_length=100)
    country: str = Field(min_length=1, max_length=100)
    star_rating: int = Field(ge=1, le=5)


class HotelResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    description: str
    address: str
    city: str
    country: str
    star_rating: int
    is_active: bool
    created_at: datetime
    updated_at: datetime


class RoomTypeCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    description: str
    max_guests: int = Field(ge=1)


class RoomTypeUpdate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    description: str
    max_guests: int = Field(ge=1)


class RoomTypeResponse(BaseModel):
    id: UUID
    name: str
    description: str
    max_guests: int


class RoomCreate(BaseModel):
    hotel_id: UUID
    room_type_id: UUID
    room_number: str = Field(min_length=1, max_length=50)
    floor: int


class RoomUpdate(BaseModel):
    room_type_id: UUID
    room_number: str = Field(min_length=1, max_length=50)
    floor: int


class RoomResponse(BaseModel):
    id: UUID
    hotel_id: UUID
    room_type_id: UUID
    room_number: str
    floor: int
    is_active: bool


class PromotionCreate(BaseModel):
    hotel_id: UUID
    name: str = Field(min_length=1, max_length=255)
    description: str = Field(min_length=1)
    discount_percent: float = Field(gt=0, le=100)
    start_date: date
    end_date: date


class PromotionResponse(BaseModel):
    id: UUID
    hotel_id: UUID
    name: str
    description: str
    discount_percent: float
    start_date: date
    end_date: date
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class ReviewCreate(BaseModel):
    author_id: UUID
    rating: int = Field(ge=1, le=5)
    comment: str = Field(min_length=1)


class ReviewUpdate(BaseModel):
    rating: int = Field(ge=1, le=5)
    comment: str = Field(min_length=1)


class ReviewResponse(BaseModel):
    id: UUID
    hotel_id: UUID
    author_id: UUID
    rating: int
    comment: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)