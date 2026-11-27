from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import DateTime, Enum, Index, text
from sqlalchemy.dialects.postgresql import DATERANGE, ExcludeConstraint, UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.domain.value_objects.availability_status import AvailabilityStatus
from app.infrastructure.persistence.database import Base


class RoomAvailabilityModel(Base):
    __tablename__ = "room_availability"

    reservation_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )

    room_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        nullable=False,
        index=True,
    )

    date_range: Mapped[object] = mapped_column(
        DATERANGE,
        nullable=False,
    )

    status: Mapped[AvailabilityStatus] = mapped_column(
        Enum(
            AvailabilityStatus,
            name="availability_status",
            native_enum=True,
        ),
        nullable=False,
    )

    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    __table_args__ = (
        Index(
            "ix_room_availability_room_status",
            "room_id",
            "status",
        ),

        ExcludeConstraint(
            ("room_id", "="),
            ("date_range", "&&"),
            name="room_availability_no_overlap",
            where=text(
                "status IN ('RESERVED', 'CONFIRMED')"
            ),
        ),
    )