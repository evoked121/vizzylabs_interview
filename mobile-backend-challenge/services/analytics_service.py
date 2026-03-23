from sqlalchemy.orm import Session
from models import Video
from typing import List
from schemas import VideoAnalyticsResponse
from services.cache_store import TTLCache


analytics_cache = TTLCache(ttl_seconds=60)


class AnalyticsService:
    def __init__(self, db: Session):
        self.db = db

    def get_top_videos_by_engagement(
        self,
        creator_id: int,
        limit: int = 10
    ) -> List[VideoAnalyticsResponse]:
        """
        Get top videos by engagement rate for a creator.
        """
        cache_key = f"analytics:creator={creator_id}:limit={limit}"
        cached = analytics_cache.get(cache_key)
        if cached is not None:
            return cached

        videos = (
            self.db.query(Video)
            .filter(Video.creator_id == creator_id)
            .all()
        )
        if not videos:
            return []

        analytics = []
        for video in videos:
            engagement_rate = 0.0
            if video.view_count > 0:
                engagement_rate = round(
                    (video.like_count + video.comment_count) / video.view_count,
                    4,
                )

            analytics.append(
                VideoAnalyticsResponse(
                    id=video.id,
                    title=video.title,
                    view_count=video.view_count,
                    like_count=video.like_count,
                    comment_count=video.comment_count,
                    engagement_rate=engagement_rate,
                )
            )

        analytics.sort(
            key=lambda item: (
                -item.engagement_rate,
                -item.view_count,
                item.id,
            )
        )
        top_videos = analytics[:limit]
        analytics_cache.set(cache_key, top_videos)
        return top_videos
