"""Fredagsbarens Streamlit-frontend (Del 2).

Kør lokalt (API'en skal køre i en anden terminal):
    uv run streamlit run app.py
"""

import os

import httpx
import streamlit as st

# Lokalt: 127.0.0.1. I Docker sættes API_URL til service-navnet "api" (se docker-compose.yml).
API_URL = os.environ.get("API_URL", "http://127.0.0.1:5001")
TIMEOUT = 2  # sekunder


def call_api(method, path, json=None):
    """Kald API'en og returnér svaret. Går det galt, vises en st.error, og der returneres None."""
    try:
        response = httpx.request(method, f"{API_URL}{path}", json=json, timeout=TIMEOUT)
        response.raise_for_status()   # 4xx/5xx bliver til httpx.HTTPStatusError
        return response
    except httpx.ConnectError:
        st.error(f"Kan ikke få forbindelse til API'en på {API_URL}. Kører den?")
    except httpx.TimeoutException:
        st.error(f"API'en svarede ikke inden for {TIMEOUT} sekunder. Prøv igen.")
    except httpx.HTTPStatusError as e:
        st.error(f"Fejl {e.response.status_code}: {e.response.json()['error']}")   # API'ens egen forklaring
    return None


st.title("🍻 Fredagsbarens events")

# 2. Mit navn: gemmes i st.session_state, så det huskes mellem klik
if "name" not in st.session_state:
    st.session_state.name = ""
st.session_state.name = st.sidebar.text_input("Dit navn", st.session_state.name)
name = st.session_state.name.strip()

# 4. Opret event. Formularen ligger før vi henter events, så et nyt event kommer med i oversigten.
st.sidebar.subheader("Opret event")
with st.sidebar.form("create_event", clear_on_submit=True):
    title = st.text_input("Titel")
    date = st.date_input("Dato")
    capacity = st.number_input("Antal pladser", min_value=1, value=10, step=1)
    if st.form_submit_button("Opret"):
        new_event = {"title": title, "date": date.isoformat(), "capacity": int(capacity)}
        if call_api("POST", "/events", json=new_event):
            st.success(f"Eventet '{title}' er oprettet.")

# Streamlit kører hele scriptet forfra ved hvert klik, så events hentes på ny hver gang
response = call_api("GET", "/events")
if response is None:
    st.stop()
events = response.json()

# 1. Oversigt
st.subheader("Oversigt")
rows = []
for event in events:
    taken = len(event["participants"])
    rows.append({
        "Titel": event["title"],
        "Dato": event["date"],
        "Tilmeldte": taken,
        "Ledige pladser": event["capacity"] - taken,   # beregnes her i frontenden
    })
st.dataframe(rows, hide_index=True)

# 3. Tilmeld og afmeld
st.subheader("Tilmeld og afmeld")
if not events:
    st.info("Der er ingen events endnu. Opret det første i sidebaren.")
    st.stop()

labels = [f"{e['title']} ({e['date']})" for e in events]
choice = st.selectbox("Vælg event", labels)
event = events[labels.index(choice)]   # samme plads i listen som det valgte navn
is_full = len(event["participants"]) >= event["capacity"]

st.write("**Deltagere:** " + (", ".join(event["participants"]) or "Ingen endnu"))
if is_full:
    st.warning("Eventet er fuldt.")

col1, col2 = st.columns(2)
with col1:
    signup = st.button("Tilmeld mig", disabled=is_full)
with col2:
    signoff = st.button("Afmeld mig")

if (signup or signoff) and not name:
    st.error("Skriv dit navn i sidebaren først.")
elif signup:
    if call_api("POST", f"/events/{event['id']}/signups", json={"name": name}):
        st.rerun()   # kør scriptet forfra, så oversigten viser det nye antal
elif signoff:
    if call_api("DELETE", f"/events/{event['id']}/signups/{name}"):
        st.rerun()
