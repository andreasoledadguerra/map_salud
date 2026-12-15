# streamlit_app.py
import streamlit as st
import folium
from streamlit_folium import st_folium
import requests
import pandas as pd
import os 

from app.data.constants import (
    PATH,
    COL_LAT,
    COL_LONG,
    EST_SALUD,
)

from app.data.process_load_data import load_data

API_URL = os.getenv("API_URL", "http://localhost:8003")  # Set default API URL if not set in environment
url_map_salud = f"{API_URL}/api/salud"

st.set_page_config(page_title="Map Salud (cliente)", layout="wide", page_icon="🏥")
st.title("Map Salud")


@st.cache_data
def get_data():
    return load_data(PATH)

df = get_data()


radius_km = st.sidebar.number_input("Radio (km)", min_value=0.1, max_value=50.0, value=1.0, step=0.1)
top_n = st.sidebar.number_input("Max resultados", min_value=1, max_value=200, value=10, step=1)
show_all = st.sidebar.checkbox("Mostrar todos los marcadores", value=False)

# Build initial map centered on the mean coordinates of the data
center_lat = float(df[COL_LAT].mean())
center_lon = float(df[COL_LONG].mean())
m = folium.Map(location=[center_lat, center_lon], zoom_start=12)

if show_all:
    for _, r in df.iterrows():
        folium.CircleMarker(location=[r[COL_LAT], r[COL_LONG]], radius=3, tooltip=EST_SALUD, color="#333").add_to(m)

st.markdown("Haz click en el mapa para seleccionar un punto y consultar la API.")

map_data = st_folium(m, width=900, height=600)

if map_data and map_data.get("last_clicked"):
    click = map_data["last_clicked"]
    lat = click["lat"]
    lng = click["lng"]
    st.sidebar.success(f"Clicked: {lat:.6f}, {lng:.6f}")

    # Llamar al endpoint POST 
    payload = {
        "lat": float(lat),
        "long": float(lng),  
        "radius_km": float(radius_km), 
        "top_n": int(top_n)
    }

    try:
        resp = requests.post(url_map_salud, json=payload, timeout=5.0)
        resp.raise_for_status()  # Raise an error for bad responses
        results = resp.json().get("results", [])

    except requests.exceptions.ConnectionError:
        st.error(f"API no disponible, ¿has levantado uvicorn?")
        st.stop()
    except requests.exceptions.RequestException as e:
        st.error(f"Error al llamar a la API: {e}")
        st.stop()

    st.subheader("Resultados desde API")
    if not results:
        st.info("No se encontraron establecimientos dentro del radio especificado.")
    else:
            df_res = pd.DataFrame(results)
            st.dataframe(df_res)

            # Mostrar mapa centrado en el primer resultado
            m2 = folium.Map(location=[results[0][COL_LAT], results[0][COL_LONG]], zoom_start=14)
            folium.Marker(
                location=[lat, lng],
                tooltip="Tu clic", 
                icon=folium.Icon(color="red")
            ).add_to(m2)
            for r in results:
                folium.CircleMarker(
                    location=[r[COL_LAT], r[COL_LONG]],
                    radius=6, 
                    tooltip=f"{r['fna']} ({r['distance_km']:.3f} km)"
                ).add_to(m2)
            st_folium(m2, width=900, height=500)