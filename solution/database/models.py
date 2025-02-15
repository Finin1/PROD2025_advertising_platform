from uuid import uuid4
from sqlalchemy.orm import DeclarativeBase, Mapped
from sqlalchemy.orm import mapped_column
from sqlalchemy import UUID


uuid_column = mapped_column(UUID, primary_key=True, default=uuid4, unique=True)


class Base(DeclarativeBase):
    ...


class Client(Base):
    __tablename__ = "clients"
    uuid: Mapped[UUID] = uuid_column._copy()
    login: Mapped[str]
    age: Mapped[int]
    location: Mapped[str]
    gender: Mapped[str]


class Advertiser(Base):
    __tablename__ = "advertisers"
    uuid: Mapped[UUID] = uuid_column._copy()
    name: Mapped[str]
