"""
Domain Value Objects & Enumerations.

Value objects are immutable, identity-less descriptors used throughout
the domain layer.  Enums define the closed sets of allowed values for
fields such as status, plan tier, and gender.
"""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel


# ── Enumerations ────────────────────────────────────────────────────


class UserStatus(str, Enum):
    """
    Lifecycle status for a User account.

    Allowed transitions (state machine):
        PENDING  -> ACTIVE   (subscription confirmed / receipt verified)
        ACTIVE   -> EXPIRED  (subscription lapses)
        EXPIRED  -> ACTIVE   (user renews)
    """

    PENDING = "pending"
    ACTIVE = "active"
    EXPIRED = "expired"


class SubscriptionPlan(str, Enum):
    """Tier of the user's subscription."""

    BASIC = "basic"
    STANDARD = "standard"
    PREMIUM = "premium"


class Gender(str, Enum):
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"


class ReceiptStatus(str, Enum):
    """
    Lifecycle of a payment receipt.

    PENDING   -> VERIFIED   (after LLM / manual verification)
    PENDING   -> REJECTED   (invalid or fraudulent receipt)
    """

    PENDING = "pending"
    VERIFIED = "verified"
    REJECTED = "rejected"


class AppointmentStatus(str, Enum):
    """
    Lifecycle of a hospital appointment.

    SCHEDULED  -> COMPLETED
    SCHEDULED  -> CANCELLED
    """

    SCHEDULED = "scheduled"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


# ── Value Objects ───────────────────────────────────────────────────


class Address(BaseModel):
    """Immutable postal / physical address."""

    street: str
    city: str
    state: str
    postal_code: str
    country: str = "Nigeria"

    class Config:
        frozen = True


class GeoLocation(BaseModel):
    """GPS coordinate pair."""

    latitude: float
    longitude: float

    class Config:
        frozen = True


class VitalReading(BaseModel):
    """
    A single vital-sign measurement captured at the kiosk.

    Units are intentionally stored alongside the value so that
    consumers never have to guess.
    """

    metric: str  # e.g. "blood_pressure", "heart_rate", "spo2"
    value: str  # string to accommodate composite values like "120/80"
    unit: str  # e.g. "mmHg", "bpm", "%"

    class Config:
        frozen = True
