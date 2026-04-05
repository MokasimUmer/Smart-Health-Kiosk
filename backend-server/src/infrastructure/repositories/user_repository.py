"""
``UserRepository`` implementation — **Receipt Upload** component.
"""

from __future__ import annotations

from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.entities.user import User
from src.domain.interfaces.repositories import UserRepository
from src.infrastructure.database.models import UserModel


class SqlUserRepository(UserRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, user_id: str) -> Optional[User]:
        stmt = select(UserModel).where(UserModel.id == user_id)
        result = await self._session.execute(stmt)
        row = result.scalars().first()
        return row.to_domain() if row else None

    async def save(self, user: User) -> User:
        stmt = select(UserModel).where(UserModel.id == user.id)
        result = await self._session.execute(stmt)
        existing = result.scalars().first()

        if existing:
            existing.phone_number = user.phone_number
            existing.full_name = user.full_name
            existing.date_of_birth = user.date_of_birth
            existing.gender = user.gender.value if user.gender else None
            existing.status = user.status.value
            existing.subscription_plan = (
                user.subscription_plan.value if user.subscription_plan else None
            )
            existing.subscription_expires_at = user.subscription_expires_at
            existing.updated_at = user.updated_at
            self._session.add(existing)
        else:
            self._session.add(UserModel.from_domain(user))

        await self._session.commit()
        return user
