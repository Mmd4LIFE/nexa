"""Private test profiles visible only to admin users."""

from __future__ import annotations

import io
from datetime import date

from PIL import Image, ImageDraw, ImageFont
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_token, new_token, utcnow
from app.models.enums import (
    AccountStatus,
    DiscoveryAvailability,
    DiscoveryMode,
    Gender,
    IdentityType,
    MediaKind,
    PostKind,
)
from app.models.identity import Interest, User, UserInterest, UserPreferences, UserSettings
from app.models.social import AnonymousLink, Connection, Conversation, ConversationParticipant, Post, PostMedia, ProfileMedia
from app.services.common import canonical_pair_str
from app.services.media import store_profile_or_post_image

BOTS = [
    {
        "tg": -91001,
        "name": "Ava Rahimi",
        "gender": Gender.WOMAN,
        "birth": date(1998, 4, 12),
        "headline": "Slow mornings and city walks",
        "bio": "Photographer. I like quiet cafes, film grain, and people who text back.",
        "occupation": "Photographer",
        "intentions": ["DATING", "FRIENDSHIP"],
        "color": (196, 92, 62),
        "connect": True,
        "caption": "Golden hour on Enghelab.",
    },
    {
        "tg": -91002,
        "name": "Nima Karimi",
        "gender": Gender.MAN,
        "birth": date(1995, 9, 3),
        "headline": "Building in public, quietly",
        "bio": "Product work by day, long walks after. Always up for a good espresso.",
        "occupation": "Product",
        "intentions": ["NETWORKING", "FRIENDSHIP"],
        "color": (62, 92, 110),
        "connect": True,
        "caption": "Desk, plant, unfinished sketch.",
    },
    {
        "tg": -91003,
        "name": "Leila Hosseini",
        "gender": Gender.WOMAN,
        "birth": date(2000, 1, 21),
        "headline": "Books, film, too much coffee",
        "bio": "If you have a bookstore recommendation I will show up.",
        "occupation": "Editor",
        "intentions": ["FRIENDSHIP", "MEETING_NEW_PEOPLE"],
        "color": (120, 72, 96),
        "connect": False,
        "caption": "Sunday reading pile.",
    },
    {
        "tg": -91004,
        "name": "Arman Rezaei",
        "gender": Gender.MAN,
        "birth": date(1992, 6, 18),
        "headline": "I cook to recover from work",
        "bio": "Architecture, running, and whatever is in season at the market.",
        "occupation": "Architect",
        "intentions": ["DATING"],
        "color": (78, 110, 74),
        "connect": False,
        "caption": "Herb oil, still warm.",
    },
    {
        "tg": -91005,
        "name": "Sara Ahmadi",
        "gender": Gender.WOMAN,
        "birth": date(2002, 11, 8),
        "headline": "New in town, old jazz",
        "bio": "Just moved. Looking for people who know the good late spots.",
        "occupation": "Student",
        "intentions": ["MEETING_NEW_PEOPLE", "FRIENDSHIP"],
        "color": (168, 118, 64),
        "connect": False,
        "caption": "First week, still unpacking vinyl.",
    },
    {
        "tg": -91006,
        "name": "Kian Moradi",
        "gender": Gender.MAN,
        "birth": date(1997, 2, 14),
        "headline": "Trail weekends",
        "bio": "If the weather is decent I disappear into the hills. Weeknights: board games.",
        "occupation": "Engineer",
        "intentions": ["FRIENDSHIP", "NETWORKING"],
        "color": (70, 86, 64),
        "connect": False,
        "caption": "Tochal before the crowd.",
    },
    {
        "tg": -91007,
        "name": "Yasmin Farzad",
        "gender": Gender.WOMAN,
        "birth": date(1993, 8, 27),
        "headline": "Design systems and ceramics",
        "bio": "I make objects with my hands when screens get loud.",
        "occupation": "Designer",
        "intentions": ["NETWORKING", "DATING"],
        "color": (142, 82, 88),
        "connect": False,
        "caption": "Kiln night.",
    },
    {
        "tg": -91008,
        "name": "Pouya Ebrahimi",
        "gender": Gender.MAN,
        "birth": date(1999, 5, 5),
        "headline": "Late-night playlists",
        "bio": "Music nerd. Will debate album openers longer than I should.",
        "occupation": "Sound",
        "intentions": ["DATING", "FRIENDSHIP"],
        "color": (88, 70, 120),
        "connect": False,
        "caption": "Studio lights, last take.",
    },
]


def _portrait(name: str, color: tuple[int, int, int], size: int = 1080) -> bytes:
    image = Image.new("RGB", (size, size), color)
    draw = ImageDraw.Draw(image)
    overlay = tuple(min(255, c + 40) for c in color)
    draw.ellipse((size * 0.12, size * 0.12, size * 0.88, size * 0.88), fill=overlay)
    initial = (name or "N")[0].upper()
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size // 3)
    except OSError:
        font = ImageFont.load_default()
    bbox = draw.textbbox((0, 0), initial, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(((size - tw) / 2, (size - th) / 2 - bbox[1] * 0.2), initial, fill=(250, 244, 235), font=font)
    buf = io.BytesIO()
    image.save(buf, format="JPEG", quality=85)
    return buf.getvalue()


async def seed_test_bots(db: AsyncSession) -> None:
    humans = await db.execute(select(User).where(User.is_test_bot.is_(False), User.deleted_at.is_(None)))
    human_list = list(humans.scalars())
    if len(human_list) == 1:
        human_list[0].is_admin = True
    admin = next((u for u in human_list if u.is_admin), human_list[0] if human_list else None)
    city = (admin.city if admin and admin.city else "Tehran") or "Tehran"

    interests = list((await db.execute(select(Interest))).scalars())
    interest_cycle = interests[:4] if interests else []

    existing = await db.execute(select(User).where(User.is_test_bot.is_(True)))
    by_tg = {u.telegram_user_id: u for u in existing.scalars()}

    created: list[User] = []
    for spec in BOTS:
        user = by_tg.get(spec["tg"])
        if not user:
            user = User(
                telegram_user_id=spec["tg"],
                telegram_username=f"nexa_bot_{abs(spec['tg'])}",
                telegram_first_name=spec["name"].split()[0],
                public_name=spec["name"],
                identity_type=IdentityType.REAL_NAME,
                first_name=spec["name"].split()[0],
                last_name=" ".join(spec["name"].split()[1:]),
                birth_date=spec["birth"],
                gender=spec["gender"],
                headline=spec["headline"],
                bio=spec["bio"],
                occupation=spec["occupation"],
                city=city,
                account_status=AccountStatus.ACTIVE,
                onboarding_completed=True,
                is_test_bot=True,
                is_admin=False,
                terms_accepted_at=utcnow(),
                age_confirmed_at=utcnow(),
                last_active_at=utcnow(),
            )
            db.add(user)
            await db.flush()
            db.add(UserSettings(user_id=user.id, discovery_enabled=True, discovery_availability=DiscoveryAvailability.ACTIVE))
            db.add(
                UserPreferences(
                    user_id=user.id,
                    min_age=22,
                    max_age=45,
                    max_distance_km=40,
                    preferred_genders=[],
                    intentions=spec["intentions"],
                    discovery_mode=DiscoveryMode.CITY,
                    city_filter=city,
                )
            )
            raw_link = new_token()
            db.add(AnonymousLink(user_id=user.id, public_token=raw_link, token_hash=hash_token(raw_link), is_active=True))
        else:
            user.public_name = spec["name"]
            user.headline = spec["headline"]
            user.bio = spec["bio"]
            user.city = city
            user.is_test_bot = True
            user.onboarding_completed = True
            user.account_status = AccountStatus.ACTIVE
        created.append(user)

    await db.flush()

    for i, (spec, user) in enumerate(zip(BOTS, created)):
        photos = await db.execute(select(func.count()).select_from(ProfileMedia).where(ProfileMedia.user_id == user.id))
        if not photos.scalar():
            raw = _portrait(spec["name"], spec["color"])
            stored = store_profile_or_post_image(user.id, raw, "image/jpeg", "profiles")
            db.add(ProfileMedia(user_id=user.id, is_primary=True, sort_order=0, **stored))
        if interest_cycle:
            have = await db.execute(select(UserInterest.interest_id).where(UserInterest.user_id == user.id))
            if not list(have.scalars()):
                pick = interest_cycle[i % len(interest_cycle) : i % len(interest_cycle) + 2] or interest_cycle[:2]
                for item in pick:
                    db.add(UserInterest(user_id=user.id, interest_id=item.id))
        posts = await db.execute(select(func.count()).select_from(Post).where(Post.owner_id == user.id))
        if not posts.scalar():
            photo_post = Post(owner_id=user.id, kind=PostKind.PHOTO, caption=None)
            db.add(photo_post)
            await db.flush()
            raw = _portrait(spec["name"], tuple(max(0, c - 30) for c in spec["color"]))
            stored = store_profile_or_post_image(user.id, raw, "image/jpeg", "posts")
            db.add(PostMedia(post_id=photo_post.id, sort_order=0, kind=MediaKind.POST, **stored))
            if spec.get("caption"):
                db.add(Post(owner_id=user.id, kind=PostKind.TEXT, caption=spec["caption"]))

        if admin and spec.get("connect"):
            ua, ub = canonical_pair_str(admin.id, user.id)
            exists = await db.execute(select(Connection).where(Connection.user_a_id == ua, Connection.user_b_id == ub))
            if not exists.scalar_one_or_none():
                db.add(Connection(user_a_id=ua, user_b_id=ub))
                conversation = Conversation()
                db.add(conversation)
                await db.flush()
                db.add(ConversationParticipant(conversation_id=conversation.id, user_id=ua))
                db.add(ConversationParticipant(conversation_id=conversation.id, user_id=ub))

    await db.commit()


async def ensure_metabase_role(db: AsyncSession, password: str) -> None:
    if not password:
        return
    from sqlalchemy import text

    safe = password.replace("'", "''")
    dbname = (await db.execute(text("SELECT current_database()"))).scalar()
    await db.execute(
        text(
            f"""
            DO $$
            BEGIN
              IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'nexa_metabase') THEN
                CREATE ROLE nexa_metabase LOGIN PASSWORD '{safe}';
              ELSE
                ALTER ROLE nexa_metabase WITH LOGIN PASSWORD '{safe}';
              END IF;
            END$$;
            """
        )
    )
    await db.execute(text(f'GRANT CONNECT ON DATABASE "{dbname}" TO nexa_metabase'))
    await db.execute(text("GRANT USAGE ON SCHEMA public TO nexa_metabase"))
    await db.execute(text("GRANT SELECT ON ALL TABLES IN SCHEMA public TO nexa_metabase"))
    await db.execute(text("ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO nexa_metabase"))
    await db.commit()
