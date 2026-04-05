"""
Smoke test for **Receipt Upload** only.

Prerequisites: server running at http://127.0.0.1:8000

Run:  python test_e2e.py
"""

import asyncio
import json
import urllib.request
import urllib.error

BASE = "http://127.0.0.1:8000"


async def seed_user() -> str:
    from src.infrastructure.database.session import async_session_factory
    from src.infrastructure.database.models import UserModel

    async with async_session_factory() as session:
        user = UserModel(
            phone_number="+2348099990001",
            full_name="Component Test User",
            status="pending",
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)
        print(f"[SEED] user_id={user.id}")
        return str(user.id)


def post_multipart(url: str, fields: dict, file_field: str, file_name: str, file_data: bytes):
    boundary = "----PythonTestBoundary"
    body = b""
    for key, val in fields.items():
        body += f"--{boundary}\r\nContent-Disposition: form-data; name=\"{key}\"\r\n\r\n{val}\r\n".encode()
    body += f"--{boundary}\r\nContent-Disposition: form-data; name=\"{file_field}\"; filename=\"{file_name}\"\r\nContent-Type: application/octet-stream\r\n\r\n".encode()
    body += file_data + f"\r\n--{boundary}--\r\n".encode()

    req = urllib.request.Request(url, data=body, method="POST")
    req.add_header("Content-Type", f"multipart/form-data; boundary={boundary}")
    return urllib.request.urlopen(req)


def main():
    user_id = asyncio.run(seed_user())

    print("\n[TEST] POST /v1/subscriptions/upload")
    try:
        r = post_multipart(
            f"{BASE}/v1/subscriptions/upload",
            fields={
                "user_id": user_id,
                "amount": "2500",
                "subscription_plan": "basic",
                "payment_reference": "REF-SMOKE-1",
            },
            file_field="file",
            file_name="receipt.png",
            file_data=b"PNG_FAKE_BYTES",
        )
        out = json.loads(r.read())
        print(f"  HTTP {r.status}")
        print(json.dumps(out, indent=2))
        assert out.get("status") == "pending"
        assert "receipt_id" in out
        print("\n=== SMOKE TEST PASSED ===")
    except urllib.error.HTTPError as e:
        print(f"  FAILED {e.code}: {e.read().decode()}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
