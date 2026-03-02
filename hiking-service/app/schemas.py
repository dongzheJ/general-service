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
    risk_score: float
    risk_level: str
    environment_type: str
    hard_triggers: List[str]

class RationInfo(BaseModel):
    daily_water_L: float
    daily_calories_kcal: float

class GearInfo(BaseModel):
    sleeping_bag_comfort_temp_c: float
    tent_wind_resistance_kmh: int
    needs_water_filter: bool

class SpecsInfo(BaseModel):
    base_layer_material: str
    outer_layer_waterproof_mm: int
    outer_layer_windproof_cfm: int
    static_insulation_g: float

class FeelsLike(BaseModel):
    forecast_temp_c: float
    static_feel_c: float
    dynamic_feel_c: float

class ClothingInfo(BaseModel):
    feels_like: FeelsLike
    specs: SpecsInfo

class GearResponse(BaseModel):
    est_time_hrs: float
    ration: RationInfo
    hardware: GearInfo
    clothing: ClothingInfo

class LogisticsResponse(BaseModel):
    destination_area: str
    search_type: str
    food_suggestions: List[str]

class FullAnalysisRequest(BaseModel):
    start_date: Optional[str] = None
    home_coords: Tuple[float, float] = (31.23, 121.47) # Default to Shanghai

class FullAnalysisResponse(BaseModel):
    metadata: Dict[str, str]
    route: RouteResponse
    weather: WeatherResponse
    risk: RiskResponse
    gear: GearResponse
    logistics: LogisticsResponse
