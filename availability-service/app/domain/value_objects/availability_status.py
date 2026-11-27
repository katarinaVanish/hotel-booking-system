from enum import Enum


class AvailabilityStatus(str, Enum):
    RESERVED = "RESERVED"
    CONFIRMED = "CONFIRMED"
    RELEASED = "RELEASED"
    EXPIRED = "EXPIRED"

    @property
    def occupies_room(self) -> bool:
        return self in {
            AvailabilityStatus.RESERVED,
            AvailabilityStatus.CONFIRMED
        }