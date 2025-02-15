from typing import Annotated
from pydantic import BaseModel
from fastapi import Body


class Stats(BaseModel):
    impressions_count: Annotated[int, Body()]  # Set limit
    clicks_count: Annotated[int, Body()]  # Set limit
    conversion: Annotated[float, Body()]  # Set limit
    spent_impressions: Annotated[float, Body()]  # Set limit
    spent_clicks: Annotated[float, Body()]  # Set limit
    spent_total: Annotated[float, Body()]  # Set limit


class DailyStats(Stats):
    date: Annotated[int, Body()]  # int32
