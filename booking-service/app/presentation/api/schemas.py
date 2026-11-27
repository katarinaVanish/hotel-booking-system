from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, EmailStr, model_validator

from app.domain.value_objects.booking_status import BookingStatus


class GuestCreateRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=200)
    email: EmailStr
    phone: str | None = Field(default=None, max_length=30)


class CreateBookingRequest(BaseModel):
    user_id: UUID
    room_id: UUID

    check_in: date
    check_out: date

    total_price: Decimal = Field(gt=0)
    currency: str = Field(min_length=3, max_length=3)

    guests: list[GuestCreateRequest] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_dates(self):
        if self.check_out <= self.check_in:
            raise ValueError("check_out must be later than check_in")
        return self


class ChangeBookingDatesRequest(BaseModel):
    new_check_in: date
    new_check_out: date

    @model_validator(mode="after")
    def validate_dates(self):
        if self.new_check_out <= self.new_check_in:
            raise ValueError("new_check_out must be later than new_check_in")
        return self


class CancelBookingRequest(BaseModel):
    reason: str = Field(min_length=3, max_length=1000)


class GuestResponse(BaseModel):
    guest_id: UUID
    full_name: str
    email: str
    phone: str | None

    model_config = ConfigDict(from_attributes=True)


class BookingResponse(BaseModel):
    booking_id: UUID
    user_id: UUID
    room_id: UUID
    availability_reservation_id: UUID

    check_in: date
    check_out: date
    nights: int

    total_price: Decimal
    currency: str

    status: BookingStatus
    payment_id: UUID | None

    guests: list[GuestResponse]

    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)