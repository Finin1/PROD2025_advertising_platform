from .Target import Target
from typing import Annotated, Any
from pydantic import BaseModel, UUID4
from fastapi import Body


class Campaign(BaseModel):
    campaign_id: UUID4
    advertiser_id: UUID4
    impressions_limit: Annotated[int, Body(ge=1)]  # Set ge and le
    clicks_limit: Annotated[int, Body(ge=1)]  # Set ge and le
    cost_per_impression: Annotated[float, Body(gt=0)]  # Set ge and le
    cost_per_click: Annotated[float, Body(gt=0)]  # Set ge and le
    ad_title: Annotated[str, Body()]  # Set limit
    ad_text: Annotated[str, Body()]  # Set limit
    start_date: Annotated[int, Body(ge=0)]  # int32
    end_date: Annotated[int, Body(ge=0)]  # int32
    targeting: Target | None  # Check


class CampaignCreate(BaseModel):
    impressions_limit: Annotated[int, Body(ge=1)]  # Set ge and le
    clicks_limit: Annotated[int, Body(ge=1)]  # Set ge and le
    cost_per_impression: Annotated[float, Body(gt=0)]  # Set ge and le
    cost_per_click: Annotated[float, Body(gt=0)]  # Set ge and le
    ad_title: Annotated[str, Body()]  # Set limit
    ad_text: Annotated[str, Body()]  # Set limit
    start_date: Annotated[int, Body(ge=0)]  # int32
    end_date: Annotated[int, Body(ge=0)]  # int32
    targeting: Target | None = None


class CampaignUpdate(BaseModel):
    cost_per_impression: Annotated[float | None, Body(gt=0)] = None  # Set ge and le
    cost_per_click: Annotated[float | None, Body(gt=0)] = None  # Set ge and le
    ad_title: Annotated[str | None, Body()] = None  # Set limit
    ad_text: Annotated[str | None, Body()] = None  # Set limit
    targeting: Target | None = None
