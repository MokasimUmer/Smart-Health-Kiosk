"""
Presentation DTOs for **Receipt Upload** (not domain entities).
"""

from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class UploadReceiptForm(BaseModel):
    """Optional reference model; the live endpoint uses Form(...) fields."""

    user_id: str
    amount: float = Field(gt=0)
    subscription_plan: str = Field(description="One of: basic, standard, premium")
    payment_reference: Optional[str] = None


class UploadReceiptResponse(BaseModel):
    receipt_id: str
    image_url: str
    status: str
