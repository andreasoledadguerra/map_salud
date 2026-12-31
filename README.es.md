# Map Salud – Buscador de Establecimientos Públicos de Salud

Haz clic en cualquier punto del mapa de la Provincia de Buenos Aires y obtén
los establecimientos públicos de salud más cercanos, ordenados por distancia.
Un backend en **FastAPI** hace una búsqueda de vecinos cercanos con distancia
haversine (`BallTree` de scikit-learn); un cliente en **Streamlit** muestra
los resultados en un mapa de **Folium**.

[English version](README.md)

![Demo](docs/demo_1.png)

## Funcionalidades

- **Establecimientos más cercanos al punto clickeado**, filtrados por radio
  (km) y cantidad máxima de resultados, ordenados por distancia de círculo
  máximo.
- **API REST** (`POST /api/salud`) con validación de entrada y salida con
  Pydantic y documentación autogenerada en `/docs`.
- **Mapa interactivo**: resultados como marcadores con tooltip (nombre y
  distancia); capa opcional con todos los establecimientos.
- **Testeado**: 19 tests con pytest que cubren la carga de datos, el cálculo de
  distancias, la validación de entrada y el endpoint de la API.
- **Dockerizado**: la API y la interfaz se levantan con un solo comando.

## Arquitectura

```
Streamlit UI ──POST /api/salud──▶ FastAPI ──▶ BallTree (haversine)
 (puerto 8501)  {lat, long,        (puerto 8003)  se construye una vez
                 radius_km, top_n}                al iniciar, desde el CSV
```

## Stack tecnológico

| Herramienta | Rol |
|---|---|
| FastAPI + Pydantic | API backend y validación de entrada/salida |
| scikit-learn (`BallTree`) | Búsqueda por radio con haversine sobre 2.768 establecimientos |
| pandas / numpy | Carga de datos y cálculo vectorizado de distancias |
| Streamlit + streamlit-folium | Frontend |
| Folium | Renderizado del mapa |
| pytest + httpx | Tests (`TestClient` de FastAPI) |
| Docker Compose | Ejecutar API e interfaz juntas |

## Inicio rápido

**Con Docker**

```bash
git clone https://github.com/andreasoledadguerra/map_salud.git
cd map_salud
docker compose up --build
```

- Interfaz: http://localhost:8501
- Documentación de la API: http://localhost:8003/docs

**Sin Docker** (requiere Python ≥ 3.11; probado en 3.12)

```bash
git clone https://github.com/andreasoledadguerra/map_salud.git
cd map_salud
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Terminal 1 – API (ejecutar desde la raíz del repo)
uvicorn app.main:app --port 8003

# Terminal 2 – Interfaz (activar el venv de nuevo antes)
streamlit run streamlit_app.py
```

**Tests**

```bash
pip install -r requirements-dev.txt
pytest
```

## Ejemplo de uso de la API

```bash
curl -s -X POST http://localhost:8003/api/salud \
  -H "Content-Type: application/json" \
  -d '{"lat": -34.92, "long": -57.95, "radius_km": 2, "top_n": 3}'
```

```json
{
    "request": {"lat": -34.92, "long": -57.95, "radius_km": 2.0, "top_n": 3},
    "results": [
        {"lat": -34.92043158, "long": -57.943167196, "fna": "Laboratorio", "distance_km": 0.6248215963919203},
        {"lat": -34.92464587, "long": -57.957099699, "fna": "Hosp. Zonal Esp. de Odontología Inf. Dr. A. M. Bollini", "distance_km": 0.8281673987938083},
        {"lat": -34.92504624, "long": -57.959481253, "fna": "Laboratorio de Prótesis Sede Ministerio de Salud", "distance_km": 1.0305711957642143}
    ]
}
```

`fna` es el nombre del establecimiento y `distance_km` la distancia en línea
recta desde el punto consultado.

Limites de entrada (fuera de ellos la API responde `422`): `lat`en [-90, 90], `long` en [-180, 180], `radius_km`mayor que 0 y como máximo 50, `top_n`entre 1 y 200.

## Datos

- **Fuente**: [Establecimientos de salud públicos (Año 2022)](https://catalogo.datos.gba.gob.ar/dataset/establecimientos-salud),
  Ministerio de Salud de la Provincia de Buenos Aires, Datos Abiertos PBA.
- **Licencia**: Creative Commons Attribution 4.0.
- **Descarga**: aprox. noviembre de 2025 (fecha del archivo: 2025-11-13).
  Año de los datos: 2022.
- **Formato**: CSV separado por punto y coma, incluido en el repo (2.840
  registros). Columnas usadas: `lat`, `long`, `fna` (nombre del
  establecimiento) y `cat` (categoría, usada solo para filtrar).
- **Filtrado** (ver `app/data/constants.py` y
  `app/data/process_load_data.py`): se excluyen 72 registros y quedan
  **2.768** establecimientos.
  - 59 por categoría: `Dirección`, `Región Sanitaria`, `Departamento`,
    `Oficina` (oficinas administrativas).
  - 10 de la categoría `Instituto`: es una simplificación, porque algunos son
    establecimientos de atención.
  - 3 cuyo nombre empieza con "Dirección" pero pertenecen a otras categorías.

## Estructura del proyecto

```
app/
├── main.py                   # App FastAPI y POST /api/salud
├── models/schemas.py         # Modelos Pydantic de entrada/salida
├── services/geospatial.py    # Distancia haversine vectorizada
└── data/
    ├── constants.py          # Ruta del CSV, columnas, categorías excluidas
    └── process_load_data.py  # Carga y filtrado del CSV
tests/                        # pytest: carga de datos, haversine, endpoint
streamlit_app.py              # Cliente Streamlit
main.ipynb                    # Análisis exploratorio de datos
establecimientos-salud-publicos.csv
Dockerfile · docker-compose.yml · .dockerignore
requirements.txt · requirements-dev.txt · pytest.ini
```

## Decisiones de diseño

- **`BallTree` con métrica haversine**: latitud y longitud son ángulos sobre
  una esfera, así que la distancia euclidiana sería incorrecta. El árbol se
  construye una vez al iniciar. Con ~2,8 mil puntos, un cálculo bruto con
  numpy también sería instantáneo; el índice está para que la búsqueda escale
  a datasets mayores.
- **Radio en radianes**: `BallTree` con haversine trabaja en radianes, así que
  la consulta recibe `radio_km / radio_tierra_km`.
- **Distancias exactas con numpy**: el árbol devuelve los candidatos dentro
  del radio y una función haversine vectorizada calcula sus distancias,
  conservando el orden de entrada. Un test compara cada distancia informada
  contra un cálculo independiente.
- **API y UI separadas**: la lógica de búsqueda la puede reutilizar cualquier
  cliente y se testea sin Streamlit.
- **Variable de entorno `API_URL`**: dentro de Docker Compose la interfaz
  llega a la API por el nombre del servicio (`http://api:8003`), no por
  `localhost`.
- **Ruta independiente del directorio de ejecución**: la ruta del CSV se
  calcula a partir de la ubicación de `constants.py`, así que la app y los
  tests funcionan desde cualquier directorio.

## Limitaciones y próximos pasos

- Distancia en línea recta, no tiempo de viaje ni ruta.
- Dataset estático de 2022. Muchos establecimientos tienen nombres genéricos
  (2.510 nombres únicos en 2.840 registros).
- Todavía no hay filtro por tipo de establecimiento, aunque la columna `cat`
  lo permitiría.
- Las reglas de exclusión son heurísticas (categoría más prefijo del nombre).
- La interfaz también lee el CSV directamente (centro del mapa y "mostrar
  todos los marcadores"). Dibujar ~2,8 mil marcadores individuales puede ser
  lento en el navegador (no medido).
- Las distancias se calculan por consulta solo sobre los candidatos; no hay
  caché ni paginación.