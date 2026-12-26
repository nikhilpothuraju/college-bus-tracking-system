import csv
from app import app

client = app.test_client()

with open("students.csv", newline="", encoding="utf-8-sig") as f:
    for row in csv.DictReader(f):
        page = client.post("/login", data={"action": "register", "role": "student",
            "username": row["roll_number"], "password": row["password"]}).text
        result = "added" if "Registered. Now log in." in page else "skipped"
        print(row["roll_number"], result)
