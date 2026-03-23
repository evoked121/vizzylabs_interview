from pydantic import BaseModel, Field
from datetime import datetime


class CreatorResponse(BaseModel):
    """Full creator response - currently used for all endpoints"""
    id: int
    username: str
    display_name: str
    follower_count: int
    total_views: int
    avg_engagement_rate: float
    created_at: datetime

    class Config:
        from_attributes = True


class CreatorFeedResponse(BaseModel):
    """Lean creator payload used by mobile feed list screens."""
    id: int
    username: str
    display_name: str
    follower_count: int


class VideoAnalyticsResponse(BaseModel):
    """Top-performing video stats for creator analytics views."""
    id: int
    title: str
    view_count: int
    like_count: int
    comment_count: int
    engagement_rate: float = Field(
        ...,
        description="(likes + comments) / views, rounded to 4 decimals",
        ge=0,
    )
