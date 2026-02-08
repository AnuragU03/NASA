from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime

class Location(BaseModel):
    lat: float
    lng: float
    name: str
    zipCode: Optional[str] = None

class Measurements(BaseModel):
    aqi: float
    pm25: float
    pm10: float
    no2: float
    o3: float
    co: float
    so2: Optional[float] = None

class AirQualityResponse(BaseModel):
    location: Location
    measurements: Measurements
    source: str
    timestamp: str
    dataAvailable: bool

class InsightRequest(BaseModel):
    city: str
    pollutant: str
    current_data: Dict[str, Any]
