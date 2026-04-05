"""
``ReceiptRepository`` implementation — **Receipt Upload** component (save only).
"""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.entities.receipt import Receipt
from src.domain.interfaces.repositories import ReceiptRepository
from src.infrastructure.database.models import ReceiptModel


class SqlReceiptRepository(ReceiptRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def save(self, receipt: Receipt) -> Receipt:
        stmt = select(ReceiptModel).where(ReceiptModel.id == receipt.id)
        result = await self._session.execute(stmt)
        existing = result.scalars().first()

        if existing:
            existing.amount = receipt.amount
            existing.currency = receipt.currency
            existing.subscription_plan = receipt.subscription_plan.value
            existing.payment_reference = receipt.payment_reference
            existing.image_url = receipt.image_url
            existing.status = receipt.status.value
            existing.verified_by = receipt.verified_by
            existing.rejection_reason = receipt.rejection_reason
            existing.reviewed_at = receipt.reviewed_at
            self._session.add(existing)
        else:
            self._session.add(ReceiptModel.from_domain(receipt))

        await self._session.commit()
        return receipt
