from typing import Annotated
from pydantic import BaseModel, Field, computed_field
from fastapi import Body


class Stats(BaseModel):
    impressions_count: Annotated[int, Body()] = 0  # Set limit
    clicks_count: Annotated[int, Body()] = 0  # Set limit
    # conversion: Annotated[float, Body()]  # Set limit
    spent_impressions: Annotated[float, Body()] = 0.0  # = Field(serialization_alias="impressions_cost", validation_alias="impressions_cost")  # Set limit
    spent_clicks: Annotated[float, Body()] = 0.0   # = Field(serialization_alias="impressions_cost", validation_alias="clicks_cost")  # Set limit
    
    @computed_field
    def conversion(self) -> float:
        if self.impressions_count == 0:
            return 0
        return round(self.clicks_count / self.impressions_count * 100, 1)
    
    @computed_field
    def spent_total(self) -> float:
        return round(self.spent_clicks + self.spent_impressions)


class DailyStats(Stats):
    date: Annotated[int, Body()]  # int32
