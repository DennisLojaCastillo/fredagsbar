"""Fredagsbarens event-API (Del 1).

Kør lokalt:
    uv run api.py

API'en lytter på http://127.0.0.1:5001 (port 5000 er optaget af AirPlay på macOS).
"""

import os

from flask import Flask, request

# Lokalt: 127.0.0.1. I Docker sættes HOST til 0.0.0.0 (se Dockerfile).
HOST = os.environ.get("HOST", "127.0.0.1")
PORT = int(os.environ.get("PORT", "5001"))

app = Flask(__name__)
app.json.ensure_ascii = False  # send æøå som rigtige bogstaver, ikke æ

# "Database": en liste af dicts i hukommelsen (forsvinder ved genstart)
events = [
    {"id": 1, "title": "Quizaften", "date": "2026-11-13", "capacity": 3, "participants": ["Anna", "Bo"]},
    {"id": 2, "title": "Brætspilsaften", "date": "2026-11-20", "capacity": 6, "participants": []},
    {"id": 3, "title": "Beerpong-turnering", "date": "2026-11-27", "capacity": 2, "participants": ["Carl", "Dina"]},
]


def find_event(event_id):
    """Returnér eventet med det id, eller None hvis det ikke findes."""
    for event in events:
        if event["id"] == event_id:
            return event
    return None


@app.get("/events")
def get_events():
    return events


@app.get("/events/<int:event_id>")
def get_event(event_id):
    event = find_event(event_id)
    if event is None:
        return {"error": f"Intet event med id {event_id}"}, 404
    return event


@app.post("/events")
def create_event():
    data = request.get_json()
    # data.get(...) giver None, hvis feltet mangler, og "" er en tom titel: begge afvises
    if not data or not data.get("title") or not data.get("date") or "capacity" not in data:
        return {"error": "title, date og capacity er påkrævet"}, 400
    if not isinstance(data["capacity"], int) or data["capacity"] < 1:
        return {"error": "capacity skal være et positivt heltal"}, 400

    new_event = {
        "id": max((e["id"] for e in events), default=0) + 1,
        "title": data["title"],
        "date": data["date"],
        "capacity": data["capacity"],
        "participants": [],
    }
    events.append(new_event)
    return new_event, 201


@app.post("/events/<int:event_id>/signups")
def sign_up(event_id):
    event = find_event(event_id)
    if event is None:
        return {"error": f"Intet event med id {event_id}"}, 404

    data = request.get_json()
    if not data or not data.get("name"):
        return {"error": "name er påkrævet"}, 400

    name = data["name"]
    if name in event["participants"]:
        return {"error": f"{name} er allerede tilmeldt"}, 409
    if len(event["participants"]) >= event["capacity"]:
        return {"error": "Eventet er fuldt"}, 409

    event["participants"].append(name)
    return event, 201


@app.delete("/events/<int:event_id>/signups/<name>")
def sign_off(event_id, name):
    event = find_event(event_id)
    if event is None:
        return {"error": f"Intet event med id {event_id}"}, 404
    if name not in event["participants"]:
        return {"error": f"{name} er ikke tilmeldt"}, 404

    event["participants"].remove(name)
    return "", 204


@app.delete("/events/<int:event_id>")
def delete_event(event_id):
    event = find_event(event_id)
    if event is None:
        return {"error": f"Intet event med id {event_id}"}, 404

    events.remove(event)
    return "", 204


if __name__ == "__main__":
    app.run(host=HOST, port=PORT, debug=True)   # debug=True: auto-reload når du gemmer filen
