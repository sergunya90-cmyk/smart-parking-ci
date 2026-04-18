import pytest

from app.models import Client
from tests.factories import ClientFactory, ParkingFactory


@pytest.mark.parametrize("route", ["/clients", "/clients/1"])
def test_get_methods(client, route):
    response = client.get(route)
    assert response.status_code == 200


def test_create_client(client, db):
    new_client_data = {
        "name": "Петр",
        "surname": "Петров",
        "credit_card": "9876",
        "car_number": "B999BB",
    }
    response = client.post("/clients", json=new_client_data)
    assert response.status_code == 201
    assert response.json["message"] == "Client created"


def test_create_parking(client, db):
    new_parking_data = {"address": "ТЦ Мега", "opened": True, "count_places": 50}
    response = client.post("/parkings", json=new_parking_data)
    assert response.status_code == 201


@pytest.mark.parking
def test_enter_parking(client, db):
    client_res = client.post(
        "/clients", json={"name": "А", "surname": "Б", "credit_card": "111"}
    )
    park_res = client.post("/parkings", json={"address": "В", "count_places": 10})

    c_id = client_res.json["id"]
    p_id = park_res.json["id"]

    response = client.post(
        "/client_parkings", json={"client_id": c_id, "parking_id": p_id}
    )
    assert response.status_code == 201
    assert response.json["message"] == "Welcome to parking"


@pytest.mark.parking
def test_exit_parking(client, db):
    response = client.delete("/client_parkings", json={"client_id": 1, "parking_id": 1})
    assert response.status_code == 200
    assert response.json["message"] == "Payment successful. Have a nice day!"


def test_create_client_with_factory(client, db):
    fake_client = ClientFactory.build()

    response = client.post(
        "/clients",
        json={
            "name": fake_client.name,
            "surname": fake_client.surname,
            "credit_card": fake_client.credit_card,
            "car_number": fake_client.car_number,
        },
    )

    assert response.status_code == 201
    assert db.session.query(Client).count() == 2


def test_create_parking_with_factory(client, db):
    fake_parking = ParkingFactory.build()

    response = client.post(
        "/parkings",
        json={
            "address": fake_parking.address,
            "opened": fake_parking.opened,
            "count_places": fake_parking.count_places,
        },
    )

    assert response.status_code == 201
