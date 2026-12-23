from pathlib import Path

PATH = Path(__file__).resolve().parents[2] / "establecimientos-salud-publicos.csv"
RADIUS_EARTH = 6371.0
COL_LAT = "lat"
COL_LONG = "long"
EST_SALUD = "fna"
KM_DISTANCE = "distance_km"
COL_CAT = "cat"
EXCLUDED_CATEGORIES = [
    "Dirección", 
    "Región Sanitaria",
    "Departamento",
    "Oficina",
    "Instituto",
]
