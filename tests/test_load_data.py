import pandas as pd
from app.data.process_load_data import load_data


def test_load_data_excludes_administrative_records(tmp_path):
    raw = pd.DataFrame({
        "lat": [10.0, 20.0, 30.0, 40.0, 50.0, 60.0],
        "long": [100.0, 110.0, 120.0, 130.0, 140.0, 150.0],
        "fna": ["Hospital A", "Oficina B", "Instituto C", "Posta D", "Dirección de Emergencias X", "Servicio de Emergencias"],
        "cat": ["Hospital","Dirección", "Instituto", "C.A.P.S", "Emergencias", "Emergencias"],
    })
    
    test_csv_path = tmp_path / "test_data.csv"
    raw.to_csv(test_csv_path, sep=";", index=False)

    loaded_df = load_data(test_csv_path)

    # Check if the loaded data matches the original data
    expected_data = pd.DataFrame({
        "lat": [10.0, 40.0, 60.0],
        "long": [100.0, 130.0, 150.0],
        "fna": ["Hospital A", "Posta D", "Servicio de Emergencias"],
    })
    pd.testing.assert_frame_equal(loaded_df, expected_data)


