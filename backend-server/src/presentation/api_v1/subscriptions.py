"""
Receipt **Upload** component — single public endpoint.

Flow: Route → UploadReceiptUseCase → Domain entities → Repositories

Other FYP components (admin verify, hospital tenant, etc.) can be added
in separate commits without mixing concerns here.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status

from src.application.subscriptions.upload_receipt import (
    UploadReceiptRequest as UCUploadRequest,
    UploadReceiptUseCase,
)
from src.domain.exceptions import DomainError
from src.presentation.dependencies import get_upload_receipt_uc
from src.presentation.schemas.receipt_schemas import UploadReceiptResponse

router = APIRouter()


@router.post(
    "/v1/subscriptions/upload",
    response_model=UploadReceiptResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Upload a payment receipt (mobile app)",
    tags=["Receipt Upload"],
)
async def upload_receipt(
    user_id: str = Form(...),
    amount: float = Form(..., gt=0),
    subscription_plan: str = Form(...),
    payment_reference: str | None = Form(None),
    file: UploadFile = File(...),
    uc: UploadReceiptUseCase = Depends(get_upload_receipt_uc),
):
    """
    Accepts multipart form data: metadata + receipt image file.

    Persists a **PENDING** ``Receipt`` and returns its id and mock storage URL.
    """
    file_data = await file.read()

    try:
        result = await uc.execute(
            UCUploadRequest(
                user_id=user_id,
                amount=amount,
                subscription_plan=subscription_plan,
                payment_reference=payment_reference,
                filename=file.filename or "receipt.bin",
                file_data=file_data,
            )
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))
    except DomainError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=exc.message
        )

    return UploadReceiptResponse(
        receipt_id=result.receipt_id,
        image_url=result.image_url,
        status=result.status,
    )
