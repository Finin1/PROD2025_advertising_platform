import os

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

from database import Base, Client, Advertiser, MLScore, Campaign


POSTGRES_CONN = os.getenv('POSTGRES_CONN', "postgres://postgres:123654789@localhost:5432/postgres")
POSTGRES_CONN = POSTGRES_CONN.replace('postgres', 'postgresql+psycopg2', 1)

engine = create_engine(POSTGRES_CONN)

# DB key functions


def create_db() -> None:
    Base.metadata.create_all(engine)


def create_session() -> Session:
    Session = sessionmaker(engine)
    return Session()


if __name__ == "__main__":
    create_db()
    with create_session() as session:
        try:
            new_client: Client = Client(name="Finin", age=18, gender="MALE", location="HERE")
            session.add(new_client)
            session.commit()
        except Exception as e:
            print(e)
            session.rollback()
