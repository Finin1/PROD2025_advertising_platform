from typing import Any
from uuid import uuid4
from sqlalchemy.orm import DeclarativeBase, Mapped
from sqlalchemy.orm import mapped_column, relationship
from sqlalchemy import UUID, ForeignKey

from schemas import Campaign as CampaignSchema


unique_uuid_column = mapped_column(UUID, primary_key=True, default=uuid4, unique=True)
uuid_column = mapped_column(UUID, primary_key=True, default=uuid4)


class Base(DeclarativeBase):
    ...


class Client(Base):
    __tablename__ = "clients"
    uuid: Mapped[UUID] = unique_uuid_column._copy()
    login: Mapped[str]
    age: Mapped[int]
    location: Mapped[str]
    gender: Mapped[str]


class Advertiser(Base):
    __tablename__ = "advertisers"
    uuid: Mapped[UUID] = unique_uuid_column._copy()
    name: Mapped[str]

    campaigns: Mapped[list["Campaign"]] = relationship(back_populates="advertiser")


class MLScore(Base):
    __tablename__ = "scores"
    client_id: Mapped[UUID] = uuid_column._copy()
    advertiser_id: Mapped[UUID] = uuid_column._copy()
    score: Mapped[int]


class Campaign(Base):
    __tablename__ = "campaigns"
    campaign_id: Mapped[UUID] = unique_uuid_column._copy()
    advertiser_id: Mapped[UUID] = mapped_column(UUID, ForeignKey("advertisers.uuid"))
    impressions_limit: Mapped[int]
    clicks_limit: Mapped[int]
    cost_per_impression: Mapped[float]
    cost_per_click: Mapped[float]
    ad_title: Mapped[str]
    ad_text: Mapped[str]
    start_date: Mapped[int]
    end_date: Mapped[int]
    
    advertiser: Mapped["Advertiser"] = relationship(back_populates="campaigns")
    target: Mapped["Target"] = relationship(back_populates="campaign")

    def convert_to_model(self) -> CampaignSchema:
        campaign_dict: dict[str, Any] = self.__dict__
        target_dict: dict[str, Any] = self.target.__dict__
        
        del campaign_dict["_sa_instance_state"]
        campaign_dict.update(**target_dict)
        campaign_dict["targeting"] = target_dict

        campaign_obj: CampaignSchema = CampaignSchema(**campaign_dict)
        
        return campaign_obj
    

class Target(Base):
    __tablename__ = "targets"
    target_id: Mapped[UUID] = unique_uuid_column._copy()
    campaign_id: Mapped[UUID] = mapped_column(UUID, ForeignKey("campaigns.campaign_id"))
    gender: Mapped[str]
    age_from: Mapped[int]
    age_to: Mapped[int]
    location: Mapped[str]
    
    campaign: Mapped["Campaign"] = relationship(back_populates="target")
