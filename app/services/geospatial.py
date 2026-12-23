import numpy as np
from sklearn.neighbors import BallTree

from app.data.constants import RADIUS_EARTH


def haversine_vectorized(
    lat_in: float,
    lon_in: float,
    lat_out: np.ndarray,
    lon_out: np.ndarray
) -> np.ndarray:
    """
    Calcula distancias Haversine en km desde un punto a cada punto de un array .
    Devuelve un array del mismo orden y largo que lat_out/lon_out.
    """
    lat1, lon1 = np.radians(lat_in), np.radians(lon_in)
    lat2, lon2 = np.radians(lat_out), np.radians(lon_out)

    a = (
        np.sin((lat2 - lat1) / 2) ** 2
        + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    )

    return 2 * RADIUS_EARTH * np.arcsin(np.sqrt(a))