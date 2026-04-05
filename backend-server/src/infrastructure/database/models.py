"""
SQLModel tables for the **Receipt Upload** component only.

Primary keys are UUID strings (portable SQLite / PostgreSQL).
"""

import uuid as _uuid
from datetime import date, datetime, timezone
from typing import Optional

from sqlalchemy import Column, String
from sqlmodel import Field, SQLModel

from src.domain.entities.receipt import Receipt as DomainReceipt
from src.domain.entities.user import User as DomainUser
from src.domain.value_objects import Gender, ReceiptStatus, SubscriptionPlan, UserStatus


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _new_id() -> str:
    return str(_uuid.uuid4())


class UserModel(SQLModel, table=True):
    __tablename__ = "users"

    id: str = Field(
        default_factory=_new_id,
        sa_column=Column(String, primary_key=True),
    )
    phone_number: str = Field(index=True, unique=True)
    full_name: str
    date_of_birth: Optional[date] = None
    gender: Optional[str] = None

    status: str = "pending"
    subscription_plan: Optional[str] = None
    subscription_expires_at: Optional[datetime] = None

    created_at: datetime = Field(default_factory=_utcnow)
    updated_at: datetime = Field(default_factory=_utcnow)

    def to_domain(self) -> DomainUser:
        return DomainUser(
            id=str(self.id),
            phone_number=self.phone_number,
            full_name=self.full_name,
            date_of_birth=self.date_of_birth,
            gender=Gender(self.gender) if self.gender else None,
            status=UserStatus(self.status),
            subscription_plan=(
                SubscriptionPlan(self.subscription_plan)
                if self.subscription_plan
                else None
            ),
            subscription_expires_at=self.subscription_expires_at,
            latest_vitals=[],
            created_at=self.created_at,
            updated_at=self.updated_at,
        )

    @classmethod
    def from_domain(cls, entity: DomainUser) -> "UserModel":
        return cls(
            id=entity.id,
            phone_number=entity.phone_number,
            full_name=entity.full_name,
            date_of_birth=entity.date_of_birth,
            gender=entity.gender.value if entity.gender else None,
            status=entity.status.value,
            subscription_plan=(
                entity.subscription_plan.value if entity.subscription_plan else None
            ),
            subscription_expires_at=entity.subscription_expires_at,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )


class ReceiptModel(SQLModel, table=True):
    __tablename__ = "receipts"

    id: str = Field(
        default_factory=_new_id,
        sa_column=Column(String, primary_key=True),
    )
    user_id: str = Field(foreign_key="users.id", index=True)
    amount: float
    currency: str = "NGN"
    subscription_plan: str
    payment_reference: Optional[str] = None
    image_url: Optional[str] = None

    status: str = "pending"
    verified_by: Optional[str] = None
    rejection_reason: Optional[str] = None

    submitted_at: datetime = Field(default_factory=_utcnow)
    reviewed_at: Optional[datetime] = None

    def to_domain(self) -> DomainReceipt:
        return DomainReceipt(
            id=str(self.id),
            user_id=str(self.user_id),
            amount=self.amount,
            currency=self.currency,
            subscription_plan=SubscriptionPlan(self.subscription_plan),
            payment_reference=self.payment_reference,
            image_url=self.image_url,
            status=ReceiptStatus(self.status),
            verified_by=self.verified_by,
            rejection_reason=self.rejection_reason,
            submitted_at=self.submitted_at,
            reviewed_at=self.reviewed_at,
        )

    @classmethod
    def from_domain(cls, entity: DomainReceipt) -> "ReceiptModel":
        return cls(
            id=entity.id,
            user_id=entity.user_id,
            amount=entity.amount,
            currency=entity.currency,
            subscription_plan=entity.subscription_plan.value,
            payment_reference=entity.payment_reference,
            image_url=entity.image_url,
            status=entity.status.value,
            verified_by=entity.verified_by,
            rejection_reason=entity.rejection_reason,
            submitted_at=entity.submitted_at,
            reviewed_at=entity.reviewed_at,
        )
