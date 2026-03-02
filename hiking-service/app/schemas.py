from pydantic import BaseModel
from typing import List, Dict, Any, Optional, Tuple

class WeatherDetails(BaseModel):
    temp_range: str
    temp_min: float
    temp_max: float
    wind_ms: float
    rain_mm: float
    msg: str

class WeatherRecommendation(BaseModel):
    date: str
    score: int
    details: WeatherDetails

class WeatherScenario(BaseModel):
    name: str
    weather: str
    temp_c: str
    temp_val: float
    wind_ms: float
    rain_mm: float

class WeatherScenarios(BaseModel):
    best: WeatherScenario
    median: WeatherScenario
    worst: WeatherScenario

class WeatherResponse(BaseModel):
    status: str
    target_date_range: Optional[str] = None
    duration_days: Optional[int] = 1
    top_dates: Optional[List[WeatherRecommendation]] = None
    scenarios: WeatherScenarios

class RouteResponse(BaseModel):
    status: str
    distance: float
    ascent: float
    max_ele: float
    start_coords: Tuple[float, float]
    end_coords: Tuple[float, float]
    geojson: Dict[str, Any]

class RiskResponse(BaseModel):
    status: str
    environment_type: str
    hard_triggers: List[str]

class RationInfo(BaseModel):
    daily_water_L: float
    daily_calories_kcal: float

class GearInfo(BaseModel):
    must: List[str]
    optional: List[str]

class GearResponse(BaseModel):
    est_time_hrs: float
    ration: RationInfo
    gear: GearInfo

class LogisticsResponse(BaseModel):
    road_dist_km: float
    destination_city: str
    transport_options: List[str]
    food_suggestions: List[str]

class FeelsLike(BaseModel):
    forecast_temp_c: float
    static_feel_c: float
    dynamic_feel_c: float

class LayeringInfo(BaseModel):
    base_layer: str
    outer_layer: str
    static_layer: str

class LayeringResponse(BaseModel):
    feels_like: FeelsLike
    layering: LayeringInfo

class FullAnalysisRequest(BaseModel):
    start_date: Optional[str] = None
    home_coords: Tuple[float, float] = (31.23, 121.47) # Default to Shanghai

class FullAnalysisResponse(BaseModel):
    route: RouteResponse
    weather: WeatherResponse
    risk: RiskResponse
    gear: GearResponse
    logistics: LogisticsResponse
    layering: LayeringResponse
