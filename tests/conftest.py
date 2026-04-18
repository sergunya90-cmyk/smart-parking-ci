from datetime import datetime

import pytest

from app import create_app
from app.models import Client, ClientParking, Parking
from app.models import db as _db


@pytest.fixture
def app():
    app = create_app("testing")

    with app.app_context():
        _db.create_all()

        test_client = Client(
            name="Иван", surname="Тестовый", credit_card="1234", car_number="A000AA"
        )
        test_parking = Parking(
            address="ул. Тестовая 1", count_places=10, count_available_places=9
        )
        _db.session.add(test_client)
        _db.session.add(test_parking)
        _db.session.commit()

        test_log = ClientParking(
            client_id=test_client.id, parking_id=test_parking.id, time_in=datetime.now()
        )
        _db.session.add(test_log)
        _db.session.commit()

        yield app

        _db.session.remove()
        _db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def db(app):
    with app.app_context():
        yield _db
