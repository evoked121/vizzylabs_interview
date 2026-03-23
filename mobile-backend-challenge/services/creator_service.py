from sqlalchemy.orm import Session
from sqlalchemy import exists
from models import Creator, Video
from typing import List
from schemas import CreatorFeedResponse
from services.cache_store import TTLCache


feed_cache = TTLCache(ttl_seconds=45)


class CreatorService:
    def __init__(self, db: Session):
        self.db = db

    def get_feed(self, page: int, page_size: int) -> List[CreatorFeedResponse]:
        """
        Get paginated creator feed.

        Returns creators ordered by follower count (most popular first).
        Only includes creators who have at least one video.
        """
        cache_key = f"feed:page={page}:size={page_size}"
        cached = feed_cache.get(cache_key)
        if cached is not None:
            return cached

        offset = (page - 1) * page_size

        # Use stable ordering so pagination does not duplicate rows across pages.
        # A tie on follower_count is broken by id.
        creators = (
            self.db.query(Creator)
            .filter(exists().where(Video.creator_id == Creator.id))
            .order_by(Creator.follower_count.desc(), Creator.id.asc())
            .offset(offset)
            .limit(page_size)
            .all()
        )

        feed_items = [
            CreatorFeedResponse(
                id=creator.id,
                username=creator.username,
                display_name=creator.display_name,
                follower_count=creator.follower_count,
            )
            for creator in creators
        ]
        feed_cache.set(cache_key, feed_items)
        return feed_items

    def get_creator_by_id(self, creator_id: int) -> Creator:
        """Get a single creator by ID"""
        return self.db.query(Creator).filter(Creator.id == creator_id).first()
