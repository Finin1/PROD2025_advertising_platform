from typing import Any
import pytest
from uuid import uuid4, UUID
from random import choice, randint
from httpx import AsyncClient, ASGITransport

from main import app
from schemas import Client


def generate_client() -> Client:
    uuid: UUID = uuid4()
    login: str = "string"
    age: int = randint(0, 100)
    location: str = "string"
    gender: str = choice(["MALE", "FEMALE"])

    new_client = Client(client_id=uuid,
                        login=login,
                        age=age,
                        location=location,
                        gender=gender)
    
    return new_client


@pytest.mark.asyncio
async def test_create_client():
    async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test"
    ) as ac:
        new_clients = [generate_client() for _ in range(5)]
        
        new_clients_dict = []
        for client in new_clients:
            client_dict = client.model_dump()
            new_clients_dict.append(client_dict)
        
        response = await ac.post("/api/client/bulk", json=new_clients_dict)
        
        assert response.status_code == 201, "Create error"

