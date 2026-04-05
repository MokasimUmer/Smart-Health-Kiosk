"""
Use Case — Upload Receipt.

Orchestrates the flow when a mobile-app user submits a payment receipt:

    1. Validate that the user exists.
    2. Upload the receipt image to storage.
    3. Create a PENDING Receipt domain entity.
    4. Persist the receipt via the repository.
"""

from __future__ import annotations

from dataclasses import dataclass

from src.domain.entities.receipt import Receipt
from src.domain.interfaces.repositories import ReceiptRepository, UserRepository
from src.domain.value_objects import SubscriptionPlan
from src.infrastructure.storage.mock_storage import MockStorageService


@dataclass
class UploadReceiptRequest:
    user_id: str
    amount: float
    subscription_plan: str  # raw string from the API
    payment_reference: str | None
    filename: str
    file_data: bytes


@dataclass
class UploadReceiptResponse:
    receipt_id: str
    image_url: str
    status: str


class UploadReceiptUseCase:
    """
    Application service that handles receipt uploads.

    Dependencies are injected through the constructor so the use case
    remains testable without a running database or file store.
    """

    def __init__(
        self,
        user_repo: UserRepository,
        receipt_repo: ReceiptRepository,
        storage: MockStorageService,
    ) -> None:
        self._user_repo = user_repo
        self._receipt_repo = receipt_repo
        self._storage = storage

    async def execute(self, req: UploadReceiptRequest) -> UploadReceiptResponse:
        # 1. Verify user exists
        user = await self._user_repo.get_by_id(req.user_id)
        if user is None:
            raise ValueError(f"User '{req.user_id}' not found.")

        # 2. Upload receipt image
        image_url = await self._storage.upload(req.filename, req.file_data)

        # 3. Build domain entity
        plan = SubscriptionPlan(req.subscription_plan)
        receipt = Receipt(
            user_id=req.user_id,
            amount=req.amount,
            subscription_plan=plan,
            payment_reference=req.payment_reference,
            image_url=image_url,
        )

        # 4. Persist
        saved = await self._receipt_repo.save(receipt)

        return UploadReceiptResponse(
            receipt_id=saved.id,
            image_url=saved.image_url or "",
            status=saved.status.value,
        )
