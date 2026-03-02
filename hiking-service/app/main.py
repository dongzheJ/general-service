from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from typing import Optional, Tuple
import json

from .schemas import (
    RouteResponse, WeatherResponse, RiskResponse, GearResponse, 
    LogisticsResponse, LayeringResponse, FullAnalysisResponse
)
from .services.route_service import RouteService
from .services.weather_service import WeatherService
from .services.risk_service import RiskService
from .services.gear_service import GearService
from .services.logistics_service import LogisticsService
from .services.layering_service import LayeringService

app = FastAPI(title="Hiking Assistant API", version="1.0.0")

# Initialize services
route_service = RouteService()
weather_service = WeatherService()
risk_service = RiskService()
gear_service = GearService()
logistics_service = LogisticsService()
layering_service = LayeringService()

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.post("/v1/analyze/route", response_model=RouteResponse)
async def analyze_route(file: UploadFile = File(...)):
    content = await file.read()
    try:
        gpx_content = content.decode("utf-8")
    except UnicodeDecodeError:
        try:
            gpx_content = content.decode("gbk")
        except:
            raise HTTPException(status_code=400, detail="Invalid file encoding")
            
    result = route_service.parse_gpx(gpx_content)
    if result["status"] == "error":
        raise HTTPException(status_code=400, detail=result["message"])
    return result

@app.post("/v1/analyze/full", response_model=FullAnalysisResponse)
async def full_analysis(
    file: UploadFile = File(...),
    home_lat: float = Form(31.2304),
    home_lon: float = Form(121.4737),
    start_date: Optional[str] = Form(None)
):
    # 1. Parse Route
    route_content = await file.read()
    try:
        gpx_content = route_content.decode("utf-8")
    except:
        gpx_content = route_content.decode("gbk", errors="ignore")
        
    route_data = route_service.parse_gpx(gpx_content)
    if route_data["status"] == "error":
        raise HTTPException(status_code=400, detail=route_data["message"])
    
    # 2. Estimate duration
    import math
    distance_km = route_data.get('distance', 10.0)
    ascent_m = route_data.get('ascent', 500.0)
    est_time_hrs = (distance_km / 5.0) + (ascent_m / 600.0)
    duration_days = math.ceil(est_time_hrs / 8.0)

    # 3. Get Weather Scenarios
    lat, lon = route_data["start_coords"]
    weather_data = await weather_service.get_scenarios(lat, lon, start_date=start_date, duration_days=int(duration_days))
    if weather_data["status"] == "error":
        raise HTTPException(status_code=500, detail=weather_data["message"])
    
    worst_scenario = weather_data["scenarios"]["worst"]
    
    # 3. Assess Risk
    risk_data = risk_service.calculate_risk(route_data, worst_scenario)
    
    # 4. Recommend Gear
    gear_data = gear_service.recommend(route_data, worst_scenario)
    
    # 5. Plan Logistics
    logistics_data = await logistics_service.get_logistics(
        (home_lat, home_lon), 
        route_data["start_coords"], 
        route_data["end_coords"]
    )
    
    # 6. Layering Recommend
    layering_data = layering_service.recommend(worst_scenario)
    
    return {
        "route": route_data,
        "weather": weather_data,
        "risk": risk_data,
        "gear": gear_data,
        "logistics": logistics_data,
        "layering": layering_data
    }
