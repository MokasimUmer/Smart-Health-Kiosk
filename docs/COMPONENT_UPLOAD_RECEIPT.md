# Component: **Receipt Upload** (Smart Health Kiosk / FYP)

This repository slice is **one assignment component**: the mobile-app flow to **upload a subscription payment receipt** (image + metadata), store it as **PENDING**, and return identifiers for later processing.

> **Clean Streak — Progress tab:** After committing, log the **full Git hash**, what this component does, tools used, and patterns (see table at the end).

---

## 1. What this component does (single responsibility)

| Step | Layer | Responsibility |
|------|--------|----------------|
| 1 | **Presentation** | `POST /v1/subscriptions/upload` — multipart form (`user_id`, `amount`, `subscription_plan`, optional `payment_reference`, `file`) |
| 2 | **Application** | `UploadReceiptUseCase` — validate user exists → upload bytes to storage port → build `Receipt` entity → persist |
| 3 | **Domain** | `User`, `Receipt`, enums (`SubscriptionPlan`, `ReceiptStatus`), `UserRepository` / `ReceiptRepository` **interfaces** |
| 4 | **Infrastructure** | SQLModel `UserModel` / `ReceiptModel`, `SqlUserRepository`, `SqlReceiptRepository`, `MockStorageService` (local folder instead of S3) |

**Out of scope for this component (future commits / other components):** admin approval, verify receipt, activate subscription, hospital tenant, appointments.

---

## 2. Ideation (cognitive load)

- **One user goal per component:** “I paid — here is my proof.”
- **API** does not touch SQLModel directly; it only calls the use case.
- **Use case** does not know HTTP or FastAPI; it only knows ports (`UserRepository`, `ReceiptRepository`, storage).
- **Domain** has no framework imports.

---

## 3. Component model / patterns

- **Clean Architecture** — dependency rule: outer layers depend inward; domain has zero infra imports.
- **Repository pattern** — persistence behind interfaces (`UserRepository`, `ReceiptRepository`).
- **Dependency injection** — FastAPI `Depends()` wires concrete repos + use case per request.
- **Adapter** — `MockStorageService` stands in for S3/Cloudinary; swap implementation without changing the use case.
- **State machine (light)** — new receipts start as `ReceiptStatus.PENDING` (verification is a **different** component later).

---

## 4. Files that belong to this component

```
backend-server/
├── main.py
├── test_e2e.py                    # optional smoke test
├── src/
│   ├── application/subscriptions/upload_receipt.py
│   ├── domain/
│   │   ├── entities/user.py, receipt.py, value_objects.py, exceptions.py
│   │   └── interfaces/repositories.py
│   ├── infrastructure/
│   │   ├── database/models.py     # User + Receipt tables only
│   │   ├── database/session.py
│   │   ├── repositories/user_repository.py, receipt_repository.py
│   │   └── storage/mock_storage.py
│   └── presentation/
│       ├── api_v1/subscriptions.py
│       ├── dependencies.py
│       └── schemas/receipt_schemas.py
```

---

## 5. How to run & test

```bash
cd backend-server
pip install -r requirements.txt
uvicorn main:app --reload
# Browser: http://127.0.0.1:8000/docs
```

With server running:

```bash
python test_e2e.py
```

---

## 6. Progress tab row (copy into Google Doc)

| Date | Commit hash (full) | Component | Tools | Design patterns |
|------|---------------------|-----------|-------|-----------------|
| *your date* | *paste:* `git log -1 --format=%H` | Receipt upload: multipart API, use case, domain `Receipt`, mock file storage, SQLModel persistence | Python, FastAPI, Pydantic, SQLModel, aiosqlite (dev) | Clean Architecture, Repository, DI, Adapter (storage) |

---

## 7. Push instructions

```bash
git remote add origin https://github.com/<you>/<repo>.git
git push -u origin main
```

Use a **dedicated repo** or a **folder** in a monorepo named e.g. `component-receipt-upload` so assessors see one clear boundary.
