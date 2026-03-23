from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.orm import Session
from typing import List
from database import get_db
from schemas import VideoAnalyticsResponse
from services.analytics_service import AnalyticsService

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/creator/{creator_id}/videos", response_model=List[VideoAnalyticsResponse])
async def get_creator_video_analytics(
    creator_id: int = Path(..., description="Creator ID", gt=0),
    limit: int = Query(10, ge=1, le=50, description="Max number of videos"),
    db: Session = Depends(get_db)
):
    """
    Get video analytics for a creator's top performing videos.

    Returns top videos sorted by engagement rate.
    """
    service = AnalyticsService(db)
    return service.get_top_videos_by_engagement(creator_id, limit)
