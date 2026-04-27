from typing import Annotated
from pydantic import BaseModel, UUID4
from fastapi import Body


class MLScore(BaseModel):
    client_id: UUID4
    advertiser_id: UUID4
    score: Annotated[int, Body(ge=0)]  # Set ge ant le
