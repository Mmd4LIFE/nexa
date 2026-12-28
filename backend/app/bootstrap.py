"""First-boot: bucket, admin user, interest catalog, test bots."""

import asyncio

from sqlalchemy import select

from app.core.config import get_settings
from app.db.session import SessionLocal
from app.models.identity import Interest
from app.services.admin import bootstrap_admin
from app.services.media import ensure_bucket
from app.services.seed_bots import ensure_metabase_role, seed_test_bots

DEFAULT_INTERESTS = [
    ("music", "Music"),
    ("travel", "Travel"),
    ("fitness", "Fitness"),
    ("food", "Food"),
    ("art", "Art"),
    ("film", "Film"),
    ("books", "Books"),
    ("tech", "Tech"),
    ("startups", "Startups"),
    ("photography", "Photography"),
    ("outdoors", "Outdoors"),
    ("coffee", "Coffee"),
    ("design", "Design"),
    ("gaming", "Gaming"),
    ("wellness", "Wellness"),
    ("languages", "Languages"),
]


async def main() -> None:
    try:
        ensure_bucket()
    except Exception:
        pass
    async with SessionLocal() as db:
        await bootstrap_admin(db)
        existing = await db.execute(select(Interest.slug))
        slugs = set(existing.scalars())
        for slug, label in DEFAULT_INTERESTS:
            if slug not in slugs:
                db.add(Interest(slug=slug, label=label))
        await db.commit()
        await seed_test_bots(db)
        try:
            await ensure_metabase_role(db, get_settings().metabase_db_password)
        except Exception:
            pass


if __name__ == "__main__":
    asyncio.run(main())
