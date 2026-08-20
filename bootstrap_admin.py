"""One-time owner bootstrap for Railway deploys.

Runs at container start. If ADMIN_USERNAME/ADMIN_PASSWORD are set and no
owner exists yet, creates the owner admin directly in the DB, then exits.
Safe to run on every boot: no-ops when an owner already exists.
"""
import asyncio
import os
import sys

sys.path.insert(0, "/code")


async def main() -> None:
    username = os.environ.get("ADMIN_USERNAME", "").strip()
    password = os.environ.get("ADMIN_PASSWORD", "").strip()
    if not username or not password:
        return

    from app.db import GetDB
    from app.db.crud.admin import create_admin, get_owner
    from app.models.admin import AdminCreate

    async with GetDB() as db:
        if await get_owner(db) is not None:
            print("bootstrap: owner already exists, skipping")
            return
        await create_admin(db, AdminCreate(username=username, password=password, role_id=1))
        print(f"bootstrap: owner '{username}' created")


if __name__ == "__main__":
    asyncio.run(main())
