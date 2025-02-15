from enum import Enum
from typing import Annotated
from pydantic import BaseModel
from fastapi import Body


class GenderEnum(str, Enum):
    male = "MALE"
    female = "FEMALE"
    all = "ALL"
    

class Target(BaseModel):
    gender: GenderEnum | None = None
    age_from: Annotated[int, Body()] | None = None  # Set limits
    age_to: Annotated[int, Body()] | None = None  # Set limits
    location: Annotated[str, Body()] | None = None  # Set mx_ln
