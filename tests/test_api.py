import numpy as np
from app.services.geospatial import haversine_vectorized

def test_reported_distance_matches_each_facility():
    payload = {"lat": -34.92, "long":-57.95, "radius_km": 5, "top_n":5}
    results = client.post("/api/salud", json=payload).json()["results"]
    for r in results:
        expected = haversine_vectorized(
            payload["lat"], payload["long"],
            np.array([r["lat"]]), np.array([r["long"]]),
        )[0]
        assert abs(r["distance_km"] - expected) < 1e-6

