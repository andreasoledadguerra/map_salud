from pydantic import BaseModel, Field
from typing import List

# Modelos Pydantic
class SaludRequestModel(BaseModel):
    lat: float = Field(ge=-90, le=90)
    long: float = Field(ge= -180, le=180)
    radius_km: float = Field(default=1.0, ge=0, le=50)
    top_n: int = Field(default=20, ge=1, le=200)

class SaludResultModel(BaseModel):
    lat: float
    long: float 
    fna: str
    distance_km: float
    
class SaludResponseModel(BaseModel):
    request: SaludRequestModel
    results: List[SaludResultModel]
