# Real-Time College Bus Tracking System (ALIET)

## Run locally
    pip install -r requirements.txt
    export DRIVER_PIN=choose-a-pin
    export GOOGLE_MAPS_API_KEY=your-key
    flask init-db
    flask run

Students: http://127.0.0.1:5000  Drivers: http://127.0.0.1:5000/driver
(On Windows PowerShell use `$env:DRIVER_PIN="..."` instead of `export`.)

## MySQL
    CREATE DATABASE bus_tracker;
Then, before `flask init-db`:

    export DATABASE_URL="mysql+pymysql://USER:PASSWORD@localhost/bus_tracker"

Without DATABASE_URL the app uses a local SQLite file.

## AWS EC2
Install Python, MySQL and nginx, run `gunicorn -w 2 -b 127.0.0.1:8000 app:app`
(with the same variables set), and proxy nginx to port 8000.
**Enable HTTPS** (for example with certbot and a domain): phones block GPS on plain HTTP.

## Before real use
- Replace the sample stops in the `stop` table with your real routes.
- Give each bus its own PIN (all start with DRIVER_PIN).
- Restrict the Maps API key to your domain.
- Arrival times are rough estimates, and route lines join stops directly rather than following roads.
