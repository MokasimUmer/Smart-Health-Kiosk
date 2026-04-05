"""
Domain Repository Interfaces (Ports) — **Receipt Upload** component only.

Concrete implementations live in ``infrastructure.repositories``.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional

from src.domain.entities.receipt import Receipt
from src.domain.entities.user import User


class UserRepository(ABC):
    """Persistence port needed to validate the uploader exists."""

    @abstractmethod
    async def get_by_id(self, user_id: str) -> Optional[User]:
        ...

    @abstractmethod
    async def save(self, user: User) -> User:
        """Insert or update (upsert)."""
        ...


class ReceiptRepository(ABC):
    """Persistence port for persisting a new receipt after upload."""

    @abstractmethod
    async def save(self, receipt: Receipt) -> Receipt:
        ...
