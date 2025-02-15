from typing import Annotated
from pydantic import BaseModel, UUID4
from fastapi import Body


class Ad(BaseModel):
    ad_id: UUID4
    ad_title: Annotated[str, Body()]  # Set limit
    ad_text: Annotated[str, Body()]  # Set limit
    advertiser_id: UUID4
