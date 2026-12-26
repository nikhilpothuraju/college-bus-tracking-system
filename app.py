import math
import os
from datetime import datetime, timezone

from flask import Flask, jsonify, render_template, request
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL", "sqlite:///bus.db")
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {"pool_pre_ping": True}
db = SQLAlchemy(app)

ONLINE_SECONDS = 120


class Bus(db.Model):
    number = db.Column(db.Integer, primary_key=True, autoincrement=False)
    pin_hash = db.Column(db.String(255), nullable=False)
    lat = db.Column(db.Float)
    lng = db.Column(db.Float)
    speed = db.Column(db.Float)  # metres per second
    updated = db.Column(db.DateTime)


class Stop(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    bus_number = db.Column(db.Integer, db.ForeignKey("bus.number"), nullable=False)
    position = db.Column(db.Integer, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    lat = db.Column(db.Float, nullable=False)
    lng = db.Column(db.Float, nullable=False)


def now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def distance_km(a, b, c, d):
    a, b, c, d = map(math.radians, (a, b, c, d))
    h = math.sin((c - a) / 2) ** 2 + math.cos(a) * math.cos(c) * math.sin((d - b) / 2) ** 2
    return 12742 * math.asin(math.sqrt(h))


@app.get("/")
def student():
    return render_template("student.html", key=os.getenv("GOOGLE_MAPS_API_KEY", ""))


@app.get("/driver")
def driver():
    return render_template("driver.html")


@app.get("/api/buses")
def buses():
    return jsonify([b.number for b in Bus.query.order_by(Bus.number)])


@app.get("/api/buses/<int:number>")
def bus_status(number):
    bus = db.get_or_404(Bus, number)
    age = (now() - bus.updated).total_seconds() if bus.updated else None
    online = age is not None and age < ONLINE_SECONDS
    stops = Stop.query.filter_by(bus_number=number).order_by(Stop.position).all()
    result = []
    for s in stops:
        eta = None
        if online:
            # Estimate: straight line x 1.3 for roads, at current speed (15-50 km/h)
            kmh = min(max((bus.speed or 0) * 3.6, 15), 50)
            eta = math.ceil(distance_km(bus.lat, bus.lng, s.lat, s.lng) * 1.3 / kmh * 60)
        result.append({"id": s.id, "name": s.name, "lat": s.lat, "lng": s.lng, "eta": eta})
    return jsonify(online=online, age=age and int(age), lat=bus.lat, lng=bus.lng, stops=result)


@app.post("/api/buses/<int:number>/location")
def update_location(number):
    data = request.get_json(silent=True) or {}
    bus = db.session.get(Bus, number)
    if not bus or not check_password_hash(bus.pin_hash, str(data.get("pin", ""))):
        return jsonify(error="Wrong bus number or PIN"), 403
    try:
        lat, lng = float(data["lat"]), float(data["lng"])
        speed = max(float(data.get("speed") or 0), 0)
        if not (-90 <= lat <= 90 and -180 <= lng <= 180):
            raise ValueError
    except (KeyError, TypeError, ValueError):
        return jsonify(error="Invalid location"), 400
    bus.lat, bus.lng, bus.speed, bus.updated = lat, lng, speed, now()
    db.session.commit()
    return jsonify(ok=True)


@app.cli.command("init-db")
def init_db():
    """Create tables and add buses with SAMPLE stops."""
    db.create_all()
    if Bus.query.first():
        print("Database already set up")
        return
    pin = os.getenv("DRIVER_PIN")
    if not pin:
        raise SystemExit("Set DRIVER_PIN first")
    sample = [("Sample stop: Bus Stand", 16.5096, 80.6186),
              ("Sample stop: Benz Circle", 16.4971, 80.6520),
              ("Sample stop: College", 16.5085, 80.6580)]
    for number in (2, 8, 11, 23):
        db.session.add(Bus(number=number, pin_hash=generate_password_hash(pin)))
        db.session.flush()
        for i, (name, lat, lng) in enumerate(sample):
            db.session.add(Stop(bus_number=number, position=i, name=name, lat=lat, lng=lng))
    db.session.commit()
    print("Database ready")


if __name__ == "__main__":
    app.run(debug=False)
from auth import init_auth
init_auth(app, db)