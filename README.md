# Map Salud - Public Health Facility Finder

Map Salud is an interactive web application built with Streamlit that visualizes the nearest health facilities, ranked by distance clicking anywhere on a map of Buenos Aires Province. A **FastAPI** backend runs a nearest-neighbour search (scikit-learn `BallTree`); a **Streamlit** renders the results on a **Folium** map.

[Versión en español](README.es,md)

![Demo](docs/demo_1.png)

## Features

- **Nearest facilities to a clicked point**, filtered by radius (km) maximum number of results, sorted by great-circle distance.
- **REST API** (`POST /api/salud`) with Pydantic request/response validation and auto-generated docs at `/docs`.
- **Interactive map**: results shown as markers with tooltips (name and distance); optional layer with all facilities.
- **Tested**: 19 pytest tests covering data loading, distance calculation, input validation and the API endpoint.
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

Input limits (outside them the API answers `422`): `lat`in [-90, 90], `long`en [-180, 180], `radius_km` greater than 0 and at most 50, `top_n`between 1 and 200.


## Data


- **Source**: [Establecimientos de salud públicos (Año 2022)](https://catalogo.datos.gba.gob.ar/dataset/establecimientos-salud),
  Ministerio de Salud de la Provincia de Buenos Aires, Datos Abiertos PBA.
- **License**: Creative Commons Attribution 4.0.
- **Retrieved**: approx. November 2025 (file timestamp: 2025-11-13).
  Dataset year: 2022.
- **Format**: semicolon-separated CSV, included in the repo (2,840 records).
  Columns used: `lat`, `long`, `fna` (facility name) and `cat` (category,
  used only for filtering).
- **Filtering** (see `app/data/constants.py` and
  `app/data/process_load_data.py`): 72 records are excluded, leaving
  **2,768** facilities.
  - 59 by category: `Dirección`, `Región Sanitaria`, `Departamento`, `Oficina`
    (administrative offices).
  - 10 of category `Instituto`: a simplification, since some of them are
    care facilities.
  - 3 whose name starts with "Dirección" but that belong to other categories.



## Project structure

```
app/
├── main.py                   # FastAPI app and POST /api/salud
├── models/schemas.py         # Pydantic request/response models
├── services/geospatial.py    # Vectorised haversine distance
└── data/
    ├── constants.py          # CSV path, column names, excluded categories
    └── process_load_data.py  # CSV loading and filtering
tests/                        # pytest: data loading, haversine, API endpoint
streamlit_app.py              # Streamlit client
main.ipynb                    # Exploratory data analysis
establecimientos-salud-publicos.csv
Dockerfile · docker-compose.yml · .dockerignore
requirements.txt · requirements-dev.txt · pytest.ini
```

## Design decisions

- **`BallTree` with haversine metric**: latitude and longitude are angles on a
  sphere, so Euclidean distance would be wrong. The tree is built once at
  startup. With ~2.8k points a brute-force numpy scan would also be
  instantaneous; the index is there so the search scales to larger datasets.
- **Radius in radians**: `BallTree` with the haversine metric works in
  radians, so the query receives `radius_km / earth_radius_km`.
- **Exact distances with numpy**: the tree returns the candidates inside the
  radius, and a vectorised haversine function computes their distances,
  preserving input order. A test compares each reported distance against an
  independent calculation.
- **Separate API and UI**: the search logic can be reused by any client and
  tested without Streamlit.
- **`API_URL` environment variable**: inside Docker Compose the UI reaches the
  API by service name (`http://api:8003`), not `localhost`.
- **Path independent of the working directory**: the CSV path is built from
  the location of `constants.py`, so the app and tests run from any directory.

## Limitations & next steps

- Straight-line distance, not travel time or route.
- Static 2022 dataset. Many facilities have generic names (2,510 unique names
  across 2,840 records).
- No facility-type filter is exposed yet, although the `cat` column would
  allow one.
- Exclusion rules are heuristic (category plus a name prefix).
- The UI also reads the CSV directly (map centre and "show all markers").
  Drawing ~2.8k individual markers may be slow in the browser (not measured).
- Distances are computed per request over the candidates only; there is no
  caching or pagination.






## Contributing

Contributions are welcome! Please fork the repository and submit a pull request with your changes.

## License

This project is licensed under the terms specified in the LICENSE file.
