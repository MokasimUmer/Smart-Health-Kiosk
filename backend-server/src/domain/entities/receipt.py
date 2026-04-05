"""
Receipt Domain Entity.

Represents a payment receipt uploaded by a user to prove subscription
payment.  The receipt goes through a verification pipeline (manual or
LLM-assisted) before the user is activated.

State machine
─────────────
    ┌─────────┐  verify()   ┌──────────┐
    │ PENDING │ ──────────> │ VERIFIED │
    └─────────┘              └──────────┘
         │
         │  reject()
         v
    ┌──────────┐
    │ REJECTED │
    └──────────┘
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Optional

from pydantic import BaseModel, Field

from src.domain.exceptions import InvalidStateTransitionError
from src.domain.value_objects import ReceiptStatus, SubscriptionPlan


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _new_id() -> str:
    return str(uuid.uuid4())


# ── Allowed state transitions ──────────────────────────────────────

_RECEIPT_STATUS_TRANSITIONS: dict[ReceiptStatus, set[ReceiptStatus]] = {
    ReceiptStatus.PENDING: {ReceiptStatus.VERIFIED, ReceiptStatus.REJECTED},
    ReceiptStatus.VERIFIED: set(),  # terminal state
    ReceiptStatus.REJECTED: set(),  # terminal state
}


class Receipt(BaseModel):
    """Core domain entity for a subscription payment receipt."""

    # ── Identity ────────────────────────────────────────────────────
    id: str = Field(default_factory=_new_id)
    user_id: str  # FK → User

    # ── Payment info ────────────────────────────────────────────────
    amount: float
    currency: str = "NGN"
    subscription_plan: SubscriptionPlan
    payment_reference: Optional[str] = None  # bank teller / tx ref

    # ── Receipt image ───────────────────────────────────────────────
    image_url: Optional[str] = None  # S3 / Cloudinary URL

    # ── Verification ────────────────────────────────────────────────
    status: ReceiptStatus = ReceiptStatus.PENDING
    verified_by: Optional[str] = None  # admin user-id or "llm"
    rejection_reason: Optional[str] = None

    # ── Audit ───────────────────────────────────────────────────────
    submitted_at: datetime = Field(default_factory=_utcnow)
    reviewed_at: Optional[datetime] = None

    # ── State-machine helpers ───────────────────────────────────────

    def _transition_to(self, target: ReceiptStatus) -> None:
        allowed = _RECEIPT_STATUS_TRANSITIONS.get(self.status, set())
        if target not in allowed:
            raise InvalidStateTransitionError(
                entity="Receipt",
                current_state=self.status.value,
                target_state=target.value,
            )
        self.status = target
        self.reviewed_at = _utcnow()

    # ── Public business actions ─────────────────────────────────────

    def verify(self, verified_by: str) -> None:
        """
        Mark the receipt as verified.

        Parameters
        ----------
        verified_by:
            Identifier of the reviewer — either an admin user-id or
            the literal string ``"llm"`` when verified automatically.
        """
        self._transition_to(ReceiptStatus.VERIFIED)
        self.verified_by = verified_by

    def reject(self, reason: str, rejected_by: str) -> None:
        """
        Mark the receipt as rejected.

        Parameters
        ----------
        reason:
            Human-readable explanation (shown to the user).
        rejected_by:
            Identifier of the reviewer.
        """
        self._transition_to(ReceiptStatus.REJECTED)
        self.rejection_reason = reason
        self.verified_by = rejected_by  # reusing field for audit

    @property
    def is_verified(self) -> bool:
        return self.status == ReceiptStatus.VERIFIED

    @property
    def is_terminal(self) -> bool:
        """True when the receipt is in a final state (VERIFIED or REJECTED)."""
        return self.status in {ReceiptStatus.VERIFIED, ReceiptStatus.REJECTED}

    class Config:
        frozen = False
