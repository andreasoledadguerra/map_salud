import numpy as np

from fastapi.testclient import TestClient

from app.main import app
from app.services.geospatial import haversine_vectorized

client = TestClient(app)

def test_reported_distance_matches_each_facility():
    payload = {"lat": -34.92, "long":-57.95, "radius_km": 5, "top_n":5}
    results = client.post("/api/salud", json=payload).json()["results"]
    assert results
    for r in results:
        expected = haversine_vectorized(
            payload["lat"], payload["long"],
            np.array([r["lat"]]), np.array([r["long"]]),
        )[0]
        assert abs(r["distance_km"] - expected) < 1e-6

def test_no_results_in_the_ocean():
    payload = {"lat": -36.0, "long": -50.0, "radius_km": 1, "top_n":5}
    r = client.post("/api/salud", json=payload).json()["results"]
    assert r.status_code == 200
    assert r.json()["results"] == []

def test_invalid_payload_returns_422():
    r = client.post("/api/salud", json={"lat": "abc"})
    assert r.status_code == 422