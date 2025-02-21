from typing import Any, Optional
from uuid import uuid4
from sqlalchemy.orm import DeclarativeBase, Mapped
from sqlalchemy.orm import mapped_column, relationship
from sqlalchemy import UUID, ForeignKey, BigInteger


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
    
    start_date: Mapped[int] = mapped_column(BigInteger())
    end_date: Mapped[int] = mapped_column(BigInteger())
    
    total_clicks: Mapped[int] = mapped_column(default=0)
    total_impressions: Mapped[int] = mapped_column(default=0)
    # clicks_cost: Mapped[float] = mapped_column(default=0.0)
    # impressions_cost: Mapped[float] = mapped_column(default=0.0)
    # clicks_count: Mapped[int] = mapped_column(default=0)
    # impressions_count: Mapped[int] = mapped_column(default=0)

    advertiser: Mapped["Advertiser"] = relationship(back_populates="campaigns")
    targeting: Mapped["Target"] = relationship(back_populates="campaign")
    statistics: Mapped[list["Statistic"]] = relationship(back_populates="campaign")


class Target(Base):
    __tablename__ = "targets"
    target_id: Mapped[UUID] = unique_uuid_column._copy()
    campaign_id: Mapped[UUID] = mapped_column(UUID, ForeignKey("campaigns.campaign_id"), unique=True)
    gender: Mapped[Optional[str]]
    age_from: Mapped[Optional[int]]
    age_to: Mapped[Optional[int]]
    location: Mapped[Optional[str]]
    
    campaign: Mapped["Campaign"] = relationship(back_populates="targeting")


class Click(Base):
    __tablename__ = "clicks"
    ad_id: Mapped[UUID] = uuid_column._copy()
    client_id: Mapped[UUID] = uuid_column._copy()


class Statistic(Base):
    __tablename__ = "statistics"
    statistic_id: Mapped[UUID] = unique_uuid_column._copy()
    campaign_id: Mapped[UUID] = mapped_column(UUID, ForeignKey("campaigns.campaign_id"))
    spent_clicks: Mapped[float] = mapped_column(default=0.0)
    spent_impressions: Mapped[float] = mapped_column(default=0.0)
    clicks_count: Mapped[int] = mapped_column(default=0)
    impressions_count: Mapped[int] = mapped_column(default=0)
    
    date: Mapped[int] = mapped_column(BigInteger())

    campaign: Mapped["Campaign"] = relationship(back_populates="statistics")
