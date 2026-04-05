"""
Dependency injection for the **Receipt Upload** component.
"""

from __future__ import annotations

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.subscriptions.upload_receipt import UploadReceiptUseCase
from src.infrastructure.database.session import get_session
from src.infrastructure.repositories.receipt_repository import SqlReceiptRepository
from src.infrastructure.repositories.user_repository import SqlUserRepository
from src.infrastructure.storage.mock_storage import MockStorageService

_storage = MockStorageService()


def get_user_repo(
    session: AsyncSession = Depends(get_session),
) -> SqlUserRepository:
    return SqlUserRepository(session)


def get_receipt_repo(
    session: AsyncSession = Depends(get_session),
) -> SqlReceiptRepository:
    return SqlReceiptRepository(session)


def get_upload_receipt_uc(
    user_repo: SqlUserRepository = Depends(get_user_repo),
    receipt_repo: SqlReceiptRepository = Depends(get_receipt_repo),
) -> UploadReceiptUseCase:
    return UploadReceiptUseCase(
        user_repo=user_repo,
        receipt_repo=receipt_repo,
        storage=_storage,
    )
