# Fredagsbarens event-system

Flask API til events og tilmeldinger, og en Streamlit-frontend, der taler med den via `httpx`.
Et event har et begrænset antal pladser. Når det er fuldt, svarer API'en `409`.

## Kør med Docker

Fra roden af repoet:

```bash
docker compose up --build
```

| Service  | Adresse                 |
|----------|-------------------------|
| Frontend | http://localhost:8501   |
| API      | http://localhost:5001   |

API'en ligger på **port 5001** og kan testes i Postman, fx `GET http://localhost:5001/events`.
Port 5000 er ikke brugt, fordi macOS bruger den til AirPlay.

## Kør lokalt uden Docker

Kræver [uv](https://docs.astral.sh/uv/). Brug to terminaler:

```bash
uv run api.py                  # terminal 1: API'en på http://127.0.0.1:5001
uv run streamlit run app.py    # terminal 2: frontenden på http://localhost:8501
```

Frontenden læser API'ens adresse fra miljøvariablen `API_URL`.
Lokalt er standarden `http://127.0.0.1:5001`. I Docker sætter `docker-compose.yml` den til `http://api:5001`.
API'en lytter på `HOST` (lokalt `127.0.0.1`). I Docker sætter `Dockerfile` den til `0.0.0.0`.

## Endpoints

| Metode | URL                               | Body                              | Succes |
|--------|-----------------------------------|-----------------------------------|--------|
| GET    | `/events`                         |                                   | 200    |
| GET    | `/events/<id>`                    |                                   | 200    |
| POST   | `/events`                         | `{"title", "date", "capacity"}`   | 201    |
| POST   | `/events/<id>/signups`            | `{"name"}`                        | 201    |
| DELETE | `/events/<id>/signups/<name>`     |                                   | 204    |
| DELETE | `/events/<id>`                    |                                   | 204    |

Fejl svarer med `{"error": "..."}` og statuskoden 400, 404 eller 409.
Den fulde dokumentation ligger i `swagger.json` og kan åbnes i [Swagger Editor](https://editor.swagger.io).
