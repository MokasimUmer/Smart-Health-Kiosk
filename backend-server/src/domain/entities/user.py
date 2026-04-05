"""
User Domain Entity.

Represents a patient / subscriber who interacts with the Smart Health Kiosk.
Contains a **state machine** that governs the `status` lifecycle:

    ┌─────────┐  activate()  ┌────────┐  expire()   ┌─────────┐
    │ PENDING │ ───────────> │ ACTIVE │ ──────────> │ EXPIRED │
    └─────────┘              └────────┘              └─────────┘
                                 ^                       │
                                 │      renew()          │
                                 └───────────────────────┘

All behaviour lives *inside* the entity so that business rules are
enforced regardless of the caller (API, CLI, test, etc.).
"""

from __future__ import annotations

import uuid
from datetime import date, datetime, timezone
from typing import Optional

from pydantic import BaseModel, Field

from src.domain.exceptions import (
    InvalidStateTransitionError,
    SubscriptionExpiredError,
)
from src.domain.value_objects import (
    Gender,
    SubscriptionPlan,
    UserStatus,
    VitalReading,
)


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _new_id() -> str:
    return str(uuid.uuid4())


# ── Allowed state transitions ──────────────────────────────────────

_USER_STATUS_TRANSITIONS: dict[UserStatus, set[UserStatus]] = {
    UserStatus.PENDING: {UserStatus.ACTIVE},
    UserStatus.ACTIVE: {UserStatus.EXPIRED},
    UserStatus.EXPIRED: {UserStatus.ACTIVE},
}


class User(BaseModel):
    """Core domain entity for a kiosk subscriber."""

    # ── Identity ────────────────────────────────────────────────────
    id: str = Field(default_factory=_new_id)
    phone_number: str
    full_name: str
    date_of_birth: Optional[date] = None
    gender: Optional[Gender] = None

    # ── Subscription / Status ───────────────────────────────────────
    status: UserStatus = UserStatus.PENDING
    subscription_plan: Optional[SubscriptionPlan] = None
    subscription_expires_at: Optional[datetime] = None

    # ── Health data (latest snapshot from the kiosk) ────────────────
    latest_vitals: list[VitalReading] = Field(default_factory=list)

    # ── Audit ───────────────────────────────────────────────────────
    created_at: datetime = Field(default_factory=_utcnow)
    updated_at: datetime = Field(default_factory=_utcnow)

    # ── State-machine helpers ───────────────────────────────────────

    def _transition_to(self, target: UserStatus) -> None:
        """
        Attempt to move the user to *target* status.

        Raises ``InvalidStateTransitionError`` if the transition is not
        in the allowed graph.
        """
        allowed = _USER_STATUS_TRANSITIONS.get(self.status, set())
        if target not in allowed:
            raise InvalidStateTransitionError(
                entity="User",
                current_state=self.status.value,
                target_state=target.value,
            )
        self.status = target
        self.updated_at = _utcnow()

    # ── Public business actions ─────────────────────────────────────

    def activate(self, plan: SubscriptionPlan, expires_at: datetime) -> None:
        """
        Activate the user after a verified receipt / payment.

        Can only be called when the user is in PENDING status.
        """
        self._transition_to(UserStatus.ACTIVE)
        self.subscription_plan = plan
        self.subscription_expires_at = expires_at

    def expire(self) -> None:
        """
        Mark the user's subscription as expired.

        Typically called by a scheduled job when ``subscription_expires_at``
        is in the past.
        """
        self._transition_to(UserStatus.EXPIRED)
        self.subscription_plan = None
        self.subscription_expires_at = None

    def renew(self, plan: SubscriptionPlan, expires_at: datetime) -> None:
        """
        Renew an expired subscription, returning the user to ACTIVE.
        """
        self._transition_to(UserStatus.ACTIVE)
        self.subscription_plan = plan
        self.subscription_expires_at = expires_at

    def record_vitals(self, readings: list[VitalReading]) -> None:
        """
        Persist the latest set of vital-sign readings from the kiosk.

        Only ACTIVE users may record vitals.
        """
        if self.status != UserStatus.ACTIVE:
            raise SubscriptionExpiredError(self.id)
        self.latest_vitals = readings
        self.updated_at = _utcnow()

    @property
    def is_active(self) -> bool:
        return self.status == UserStatus.ACTIVE

    @property
    def is_subscription_valid(self) -> bool:
        """True when the subscription has not yet lapsed."""
        if self.subscription_expires_at is None:
            return False
        return _utcnow() < self.subscription_expires_at

    class Config:
        # Entities are *mutable* — they encapsulate behaviour that changes state.
        frozen = False
