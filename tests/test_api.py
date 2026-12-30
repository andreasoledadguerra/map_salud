import numpy as np
import pytest

from fastapi.testclient import TestClient

from app.main import app
from app.services.geospatial import haversine_vectorized

client = TestClient(app)

# Cases that the API must reject (answer 422)
INVALID_PAYLOADS = [
    {"lat": 91, "long": -57.95},
    {"lat": -34.92, "long": 181},
    {"lat": -34.92, "long": -57.95, "radius_km": 0},
    {"lat": -34.92, "long": -57.95, "radius_km": 51},
    {"lat": -34.92, "long": -57.95, "top_n": 0},
    {"lat": -34.92, "long": -57.95, "top_n": 201},
]

# Exact limit values that the API must accept (answer 200)
BOUNDARY_PAYLOADS = [
    {"lat": 90, "long": 0},
    {"lat": -90, "long": -180},
    {"lat": 0, "long": 180},
    {"lat": -34.92, "long": -57.95, "radius_km": 50, "top_n": 200},
]

@pytest.mark.parametrize("payload", INVALID_PAYLOADS)
def test_out_of_range_payload_returns_422(payload):
    assert client.post("/api/salud", json=payload).status_code == 422


@pytest.mark.parametrize("payload", BOUNDARY_PAYLOADS)
def test_boundary_values_are_accepted(payload):
    assert client.post("/api/salud", json=payload).status_code == 200


def test_nearest_facilities_sorted_and_within_radius():
    payload = {"lat": -34.92, "long":-57.95, "radius_km": 5, "top_n":5}
    r = client.post("/api/salud", json=payload)
    assert r.status_code == 200
    results = r.json()["results"]
    assert 0 < len(results) <= 5
    distances = [x["distance_km"] for x in results]
    assert distances == sorted(distances)
    assert all(d <= 5.001 for d in distances)

def test_no_results_in_the_ocean():
    payload = {"lat": -36.0, "long": -50.0, "radius_km": 1, "top_n":5}
    r = client.post("/api/salud", json=payload)
    assert r.status_code == 200
    assert r.json()["results"] == []

def test_invalid_payload_returns_422():
    r = client.post("/api/salud", json={"lat": "abc"})
    assert r.status_code == 422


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