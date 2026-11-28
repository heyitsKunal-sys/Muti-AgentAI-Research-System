import asyncio

from backend.auth import verify_password
from backend.database import users_collection


async def find_login_user(email: str) -> dict | None:
    return await users_collection.find_one(
        {"email": email},
        projection={
            "_id": 1,
            "email": 1,
            "name": 1,
            "password_hash": 1,
            "is_verified": 1,
            "plan": 1,
            "subscription_status": 1,
        },
    )


async def verify_login_password(
    password: str,
    password_hash: str,
) -> bool:
    return await asyncio.to_thread(
        verify_password,
        password,
        password_hash,
    )
