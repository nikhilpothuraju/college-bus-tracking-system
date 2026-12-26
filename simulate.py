import time
from app import app, db, Bus, now

lat, lng = 16.5096, 80.6186
with app.app_context():
    bus = db.session.get(Bus, 8)
    while True:
        bus.lat, bus.lng, bus.speed, bus.updated = lat, lng, 8, now()
        db.session.commit()
        print("Test location sent:", round(lat, 4), round(lng, 4))
        lat -= 0.0002
        lng += 0.0006
        time.sleep(5)
