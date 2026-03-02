from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from typing import Optional, Tuple
import json

from .schemas import (
    RouteResponse, WeatherResponse, RiskResponse, GearResponse, 
    LogisticsResponse, FullAnalysisResponse
)
from .services.route_service import RouteService
from .services.weather_service import WeatherService
from .services.risk_service import RiskService
from .services.gear_service import GearService
from .services.logistics_service import LogisticsService

app = FastAPI(title="Hiking Assistant API", version="1.0.0")

# Initialize services
route_service = RouteService()
weather_service = WeatherService()
risk_service = RiskService()
gear_service = GearService()
logistics_service = LogisticsService()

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
        route_data["end_coords"]
    )
    
    return {
        "metadata": {
            "risk.risk_score": "0-100的量化风险分数。分数越高风险越大，受海拔、撤离难度、天气恶劣程度等影响。",
            "risk.risk_level": "基于risk_score得出的文本风险定级（低/中/高/极高风险），仅作展示使用。",
            "gear.hardware.sleeping_bag_comfort_temp_c": "推荐睡袋的舒适温标（摄氏度）。基于路线极端低温和海拔计算出的硬指标。",
            "gear.hardware.tent_wind_resistance_kmh": "推荐帐篷的抗风等级要求（千米/小时）。",
            "gear.clothing.specs.base_layer_material": "推荐内层贴身衣物的材质（merino_wool/synthetic），依据湿度和气温推断。",
            "gear.clothing.specs.outer_layer_waterproof_mm": "推荐外层冲锋衣的防水等级上限要求（毫米水柱）。值为0表示无降雨无需冲锋衣。",
            "gear.clothing.specs.outer_layer_windproof_cfm": "推荐外层冲锋衣的透气防风指数（CFM）。越接近0代表对防风性能要求越高（风大），10以上代表常规要求。",
            "gear.clothing.specs.static_insulation_g": "推荐静态保暖层（羽绒/棉服）的充绒量基准（克）。参考值，天越冷要求充绒量越高。",
            "gear.clothing.feels_like.static_feel_c": "暴露在风中且无高强度运动时的体感温度（计算了严重风寒效应的纯温度）。",
            "gear.clothing.feels_like.dynamic_feel_c": "徒步运动状态下的核心体感温度（已抵消部分风寒）。"
        },
        "route": route_data,
        "weather": weather_data,
        "risk": risk_data,
        "gear": gear_data,
        "logistics": logistics_data
    }
