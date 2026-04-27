from typing import Annotated, Any
from pydantic import BaseModel, UUID4
from fastapi import Body


class Advertiser(BaseModel):
    advertiser_id: UUID4
    name: Annotated[str, Body()]  # Limit len

    def model_dump(
        self,
        *,
        mode="python",
        include=None,
        exclude=None,
        context=None,
        by_alias=False,
        exclude_unset=False,
        exclude_defaults=False,
        exclude_none=False,
        round_trip=False,
        warnings=True,
        serialize_as_any=False,
    ) -> dict[str, Any]:
        dumped_obj = super().model_dump(
            mode=mode,
            include=include,
            exclude=exclude,
            context=context,
            by_alias=by_alias,
            exclude_unset=exclude_unset,
            exclude_defaults=exclude_defaults,
            exclude_none=exclude_none,
            round_trip=round_trip,
            warnings=warnings,
            serialize_as_any=serialize_as_any,
        )
        dumped_obj["advertiser_id"] = str(dumped_obj["advertiser_id"])
        return dumped_obj
    

class AdvertiserUpsert(Advertiser):
    ...