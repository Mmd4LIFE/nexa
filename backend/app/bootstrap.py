"""First-boot: bucket, admin user, interest catalog."""

import asyncio

from sqlalchemy import select

from app.db.session import SessionLocal
from app.models.identity import Interest
from app.services.admin import bootstrap_admin
from app.services.media import ensure_bucket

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


if __name__ == "__main__":
    asyncio.run(main())
