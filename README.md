# Map Salud - Public Health Facility Finder

Map Salud is an interactive web application built with Streamlit that visualizes the nearest health facilities, ranked by distance clicking anywhere on a map of Buenos Aires Province. A **FastAPI** backend runs a nearest-neighbour search (scikit-learn `BallTree`); a **Streamlit** renders the results on a **Folium** map.

[Versión en español](README.es,md)

![Demo](docs/demo_1.png)

## Features

- **Nearest facilities to a clicked point**, filtered by radius (km) maximum number of results, sorted by great-circle distance.
- **REST API** (`POST /api/salud`) with Pydantic request/response validation and auto-generated docs at `/docs`.
- **Interactive map**: results shown as markers with tooltips (name and distance); optional layer with all facilities.
- **Tested**: 9 pytest tests covering data loading, distance calculation and the API endpoint.
- **Dockerised**: API and UI start with a single command.

## Architecture

```
Streamlit UI ---POST /api/salud---> FastAPI---> Balltree (haversine) (port 8501) {lat, long, radius_km, top_n}  (port 8003) built once at startup  from the CSV

```

## Tech stack

| Tool | Role |
| --- | --- |
| FastAPI + Pydantic | Backend API request/response validation |
| scikit-learn (`BallTree`) | Haversine radius search over 2768 facilities |
| pandas / numpy | Data loading and vectorised distance calculation |
| Streamlit + streamlit-folium | Frontend |
| Folium | Map rendering |
| pytest + httpx | Tests (FastAPI `TestClient`) |
| Docker Compose | Running API and UI together |


## Quick start

**With Docker**

```bash
git clone https://github.com/andreasoledadguerra/map_salud.git
cd map_salud
docker compose up --build
```

- UI: http://localhost:8501
- API docs: http://localhost:8003/docs

**Without Docker** (requires Python ≥ 3.11; tested on 3.12)

```bash
git clone https://github.com/andreasoledadguerra/map_salud.git
cd map_salud
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Terminal 1 - API (run frfom the repo root)
uvicorn app.main:app --port 8003

# Terminal 2 - UI (activate the venv again first)
streamlit run streamlit_app.py
```


**Tests**

```bash
pip install -r requirements-dev.txt
pytest
```

## API example

```bash
curl -s -X POST http://localhost:8003/api/salud \
   -H "Content-Type: application/json" \
   -d '{"lat": -34.92, "long": -57.95, "radius_km": 2, "top_n": 3}'
```

```json
{
   "request":{"lat": -34.92, "long": -57.95, "radius_km": 2.0, "top_n": 3}'
   "results": [
      {"lat": -34.92043158, "long": -57.943167196, "fna": "Laboratorio", "distance_km": 0.6248215963919203},
      {"lat": -34.92464587, "long": -57.957099699, "fna": "Hosp. Zonal Esp. de Odontología Inf. Dr. A. M. Bollini", "distance_km": 0.8281673987938083},
      {"lat": -34.92504624, "long": -57.959481253, "fna": "Laboratorio de Prótesis Sede Ministerio de Salud", "distance_km": 1.0305711957642143},
   ]
}
```

`fna` is the facility name, `distance_km`the straight-line distance from queried point.

## Data

- **Source**: [Establecimientos de salud públicos (Año 2022)](https://catalogo.datos.)






## Contributing

Contributions are welcome! Please fork the repository and submit a pull request with your changes.

## License

This project is licensed under the terms specified in the LICENSE file.
