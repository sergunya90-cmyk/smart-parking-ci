from datetime import datetime

from flask import jsonify, request

from .models import Client, ClientParking, Parking, db


def register_routes(app):
    @app.route("/clients", methods=["GET"])
    def get_clients():
        clients = Client.query.all()
        result = [
            {
                "id": c.id,
                "name": c.name,
                "surname": c.surname,
                "car_number": c.car_number,
            }
            for c in clients
        ]
        return jsonify(result), 200

    @app.route("/clients/<int:client_id>", methods=["GET"])
    def get_client(client_id):
        c = Client.query.get_or_404(client_id)
        return (
            jsonify(
                {
                    "id": c.id,
                    "name": c.name,
                    "surname": c.surname,
                    "car_number": c.car_number,
                }
            ),
            200,
        )

    @app.route("/clients", methods=["POST"])
    def create_client():
        data = request.get_json()
        new_client = Client(
            name=data["name"],
            surname=data["surname"],
            credit_card=data.get("credit_card"),
            car_number=data.get("car_number"),
        )
        db.session.add(new_client)
        db.session.commit()
        return jsonify({"message": "Client created", "id": new_client.id}), 201

    @app.route("/parkings", methods=["POST"])
    def create_parking():
        data = request.get_json()
        new_parking = Parking(
            address=data["address"],
            opened=data.get("opened", True),
            count_places=data["count_places"],
            count_available_places=data["count_places"],
        )
        db.session.add(new_parking)
        db.session.commit()
        return jsonify({"message": "Parking created", "id": new_parking.id}), 201

    @app.route("/client_parkings", methods=["POST"])
    def enter_parking():
        data = request.get_json()
        client_id = data.get("client_id")
        parking_id = data.get("parking_id")

        parking = Parking.query.get_or_404(parking_id)

        if not parking.opened:
            return jsonify({"error": "Parking is closed"}), 403

        if parking.count_available_places <= 0:
            return jsonify({"error": "No available places"}), 403

        new_log = ClientParking(
            client_id=client_id, parking_id=parking_id, time_in=datetime.now()
        )
        parking.count_available_places -= 1

        db.session.add(new_log)
        db.session.commit()
        return jsonify({"message": "Welcome to parking"}), 201

    @app.route("/client_parkings", methods=["DELETE"])
    def exit_parking():
        data = request.get_json()
        client_id = data.get("client_id")
        parking_id = data.get("parking_id")

        log = ClientParking.query.filter_by(
            client_id=client_id, parking_id=parking_id, time_out=None
        ).first()
        if not log:
            return jsonify({"error": "Vehicle not found on parking"}), 404

        client = Client.query.get(client_id)
        parking = Parking.query.get(parking_id)

        if not client.credit_card:
            return jsonify({"error": "No credit card linked for payment"}), 402

        log.time_out = datetime.now()
        parking.count_available_places += 1
        db.session.commit()

        return jsonify({"message": "Payment successful. Have a nice day!"}), 200
