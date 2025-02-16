from uuid import uuid4
from sqlalchemy.orm import DeclarativeBase, Mapped
from sqlalchemy.orm import mapped_column, relationship
from sqlalchemy import UUID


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
    client_uuid: Mapped[UUID] = uuid_column._copy()
    advertiser_uuid: Mapped[UUID] = uuid_column._copy()
    score: Mapped[int]


class Campaign(Base):
    __tablename__ = "campaigns"
    campaign_uuid: Mapped[UUID] = unique_uuid_column._copy()
    advertiser_uuid: Mapped[UUID] = uuid_column._copy()
    impressions_limit: Mapped[int]
    clicks_limit: Mapped[int]
    cost_per_impression: Mapped[float]
    cost_per_click: Mapped[float]
    ad_title: Mapped[str]
    ad_text: Mapped[str]
    start_date: Mapped[int]
    end_date: Mapped[int]

    advertiser: Mapped["Advertiser"] = relationship(back_populates="campaigns")
