from enum import Enum


class UserRole(str, Enum):
    CUSTOMER = "CUSTOMER"
    HOTEL_MANAGER = "HOTEL_MANAGER"
    ADMIN = "ADMIN"