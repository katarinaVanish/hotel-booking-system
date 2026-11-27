from uuid import UUID, uuid4

from sqlalchemy import (
    Boolean,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.persistence.base import Base


class RoomModel(Base):
    __tablename__ = "rooms"

    __table_args__ = (
        UniqueConstraint(
            "hotel_id",
            "room_number",
            name="uq_room_hotel_room_number",
        ),
    )

    id: Mapped[UUID] = mapped_column(
        primary_key=True,
        default=uuid4,
    )

    hotel_id: Mapped[UUID] = mapped_column(
        ForeignKey("hotels.id"),
        nullable=False,
    )

    room_type_id: Mapped[UUID] = mapped_column(
        ForeignKey("room_types.id"),
        nullable=False,
    )

    room_number: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    floor: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
    )