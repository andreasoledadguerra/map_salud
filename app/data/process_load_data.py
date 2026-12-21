import pandas as pd

from app.data.constants import (
    PATH,
    COL_LAT,
    COL_LONG,
    COL_CAT,
    EST_SALUD,
    EXCLUDED_CATEGORIES,
)

# Function to load data 
def load_data(path=PATH) -> pd.DataFrame:
    df = pd.read_csv(path, delimiter=";")
    df = df[~df[COL_CAT].isin(EXCLUDED_CATEGORIES)]
    df = df[~df[EST_SALUD].str.startswith("Dirección", na=False)]
    df = df[[COL_LAT , COL_LONG, EST_SALUD]].copy()
    df[COL_LAT] = df[COL_LAT].astype(float)
    df[COL_LONG] = df[COL_LONG].astype(float)
    df[EST_SALUD] = df[EST_SALUD].astype(str)
    
    return df.reset_index(drop=True)
