import os
from fastapi.responses import JSONResponse
import uvicorn

from pydantic import UUID4
from sqlalchemy import select, Select
from fastapi import FastAPI
from fastapi.exceptions import HTTPException
from schemas import GenderEnum, Advertiser as AdvertiserSchema, Client as ClientSchema
from database import create_db, create_session  # mb refactor
from database import Client, Advertiser


class NotFound(HTTPException):  # Rename
    pass


app = FastAPI(root_path="/api")


@app.get("/ping")
async def ping():
    return "Hello, World!"


# Clients
@app.post("/client/bulk")
async def create_client(new_clients_request: list[ClientSchema]):
    with create_session() as session:
        try:
            for new_client_request in new_clients_request:
                # Catch wrong data
                client_uuid: UUID4 = UUID4(str(new_client_request.client_id))
                login: str = new_client_request.login
                age: int = new_client_request.age
                location: str = new_client_request.location
                gender: GenderEnum = new_client_request.gender

                new_client: Client = Client(
                    uuid=client_uuid,
                    login=login,
                    age=age,
                    location=location,
                    gender=gender,
                )

                statement: Select = select(Client).where(Client.uuid == client_uuid)
                old_client: Client | None = session.scalars(statement).one_or_none()

                if old_client is None:
                    session.add(new_client)
                else:
                    session.merge(new_client)
            session.commit()
        except Exception as e:
            print(e)
            session.rollback()
            #  raise WrongData
    return JSONResponse(
        content=[client.model_dump() for client in new_clients_request], status_code=201
    )  # Create OK obj


@app.get("/client/{clientId}")
async def get_client_by_id(clientId: UUID4) -> ClientSchema:
    with create_session() as session:
        statement: Select = select(Client).where(
            Client.uuid == clientId
        )  # Catch uuid len error
        client: Client | None = session.scalars(statement).one_or_none()

        if client is None:
            raise NotFound(status_code=404)

        uuid: UUID4 = client.uuid
        login: str = client.login
        age: int = client.age
        location: str = client.location
        gender: GenderEnum = GenderEnum(client.gender)  # Catch wrong gender error

        response: ClientSchema = ClientSchema(
            client_id=uuid, login=login, age=age, location=location, gender=gender
        )
    return response


# Advertisers
@app.get("/advertisers/{advertiserId}")
async def get_advertiser_by_id(advertiserId: UUID4):
    with create_session() as session:
        statement: Select = select(Advertiser).where(
            Advertiser.uuid == advertiserId
        )  # Catch uuid len error
        advertiser: Advertiser | None = session.scalars(statement).one_or_none()

        if advertiser is None:
            raise NotFound(status_code=404)

        advertiser_uuid: UUID4 = advertiser.uuid
        name: str = advertiser.name

        response: AdvertiserSchema = AdvertiserSchema(
            advertiser_id=advertiser_uuid, name=name
        )
    return response


@app.post("/advertisers/bulk")
async def create_advertiser(new_advertisers_request: list[AdvertiserSchema]):
    with create_session() as session:
        try:
            # Catch wrong data
            for new_advertiser_request in new_advertisers_request:
                advertiser_uuid: UUID4 = UUID4(
                    str(new_advertiser_request.advertiser_id)
                )
                name: str = new_advertiser_request.name

                new_advertiser: Advertiser = Advertiser(uuid=advertiser_uuid, name=name)

                statement: Select = select(Advertiser).where(
                    Advertiser.uuid == advertiser_uuid
                )
                old_advertiser: Advertiser | None = session.scalars(
                    statement
                ).one_or_none()

                if old_advertiser is None:
                    session.add(new_advertiser)
                else:
                    session.merge(new_advertiser)
            session.commit()
        except Exception as e:
            print(e)
            session.rollback()
            # raise WrongData
    return JSONResponse(
        content=[advertiser.model_dump() for advertiser in new_advertisers_request],
        status_code=201
    )  # Create OK obj


if __name__ == "__main__":
    create_db()
    host: str = os.getenv("SERVER_HOST", "0.0.0.0")
    port: int = int(os.getenv("SERVER_PORT", 8080))
    uvicorn.run(app=app, host=host, port=port)
