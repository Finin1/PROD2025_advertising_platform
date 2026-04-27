from typing import Annotated
from pydantic import BaseModel, computed_field
from fastapi import Body


class Time(BaseModel):
    current_date: Annotated[int, Body(ge=0)]
