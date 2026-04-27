from typing import Annotated
from pydantic import BaseModel, UUID4, Field
from fastapi import Body


class Ad(BaseModel):
    ad_id: UUID4 = Field(validation_alias="campaign_id")
    ad_title: Annotated[str, Body()]  # Set limit
    ad_text: Annotated[str, Body()]  # Set limit
    advertiser_id: UUID4


class AdClick(BaseModel):
    client_id: UUID4
