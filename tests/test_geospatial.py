import numpy as np
from app.services.geospatial import haversine_vectorized


def test_zero_distance():
    d = haversine_vectorized(10.0, 20.0, np.array([10.0]), np.array([20.0]))
    assert d[0] == 0.0


def test_preserves_input_order():

    d = haversine_vectorized(0.0, 0.0, np.array([0.0, 0.0]), np.array([10.0, 1.0]))
    assert d[0] > d[1]


def test_empty_input():
    d = haversine_vectorized(0.0,20.0, np.array([]), np.array([]))
    assert d.shape == (0,)


def test_known_distances():

    d = haversine_vectorized(0.0, 0.0, np.array([1.0]), np.array([0.0]))
    np.testing.assert_allclose(d, np.array([111.195]), rtol=1e-4)



#def test_haversine_vectorized():
#    
#    # Test data
#    lat1 = 10.0
#    lon1 = 20.0
#    lat2_arr = np.array([10.0, 11.0, 12.0])
#    lon2_arr = np.array([20.0, 21.0, 22.0])
#
#    # Calculate distances
#    distances = haversine_vectorized(lat1, lon1, lat2_arr, lon2_arr)
#    
#    # Expected distances calculated manually or from a reliable source 
#    expected_distances = np.array([0.0, 155.941215, 311.622025])
#
#    # Assert that the calculated distances are close to the expected distances
#    np.testing.assert_allclose(distances, expected_distances, rtol=1e-3)
    