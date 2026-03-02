import httpx
from typing import Dict, Any, List, Optional
import asyncio

class WeatherService:
    def __init__(self):
        self.base_url = "https://api.open-meteo.com/v1/forecast"

    async def get_weather_forecast(self, lat: float, lon: float) -> List[Dict[str, Any]]:
        params = {
            "latitude": lat,
            "longitude": lon,
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,windspeed_10m_max",
            "timezone": "auto"
        }
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(self.base_url, params=params, timeout=10.0)
                if response.status_code == 200:
                    data = response.json()
                    return self._process_daily_data(data.get("daily", {}))
            except Exception as e:
                print(f"Weather API error: {e}")
        return []

    def _process_daily_data(self, daily: Dict[str, Any]) -> List[Dict[str, Any]]:
        if not daily or "time" not in daily:
            return []
        
        results = []
        for i in range(len(daily["time"])):
            date = daily["time"][i]
            t_max = daily["temperature_2m_max"][i]
            t_min = daily["temperature_2m_min"][i]
            rain = daily["precipitation_sum"][i]
            wind = daily["windspeed_10m_max"][i] / 3.6  # km/h to m/s
            
            score = 100
            if wind > 16: score -= 80
            elif wind > 8: score -= (wind - 8) * 5
            
            if rain > 20: score -= 70
            elif rain > 0: score -= rain * 3
            
            if t_min < -5: score -= (abs(t_min) - 5) * 5
            
            results.append({
                "date": date,
                "score": max(0, round(score)),
                "details": {
                    "temp_range": f"{t_min}°C~{t_max}°C",
                    "temp_min": t_min,
                    "temp_max": t_max,
                    "wind_ms": round(wind, 1),
                    "rain_mm": rain,
                    "msg": "晴朗/多云" if rain == 0 else f"小雨 {rain}mm" if rain < 10 else "大雨/暴雨"
                }
            })
        return results

    async def get_scenarios(self, lat: float, lon: float, start_date: Optional[str] = None, duration_days: int = 1) -> Dict[str, Any]:
        recommendations = await self.get_weather_forecast(lat, lon)
        if not recommendations:
            return {"status": "error", "message": "无法获取天气数据"}
            
        # Find specified date or fallback to best day
        target_indices = []
        if start_date:
            for i, rec in enumerate(recommendations):
                if rec["date"] == start_date:
                    # Find consecutive days for duration
                    for j in range(i, min(i + duration_days, len(recommendations))):
                        target_indices.append(j)
                    break
        
        show_top_dates = True
        if target_indices:
            show_top_dates = False
        else:
            # Fallback: Sort by score and pick best start day for duration
            best_score = -1
            best_idx = 0
            for i in range(len(recommendations) - duration_days + 1):
                window_score = sum(recommendations[j]["score"] for j in range(i, i + duration_days)) / duration_days
                if window_score > best_score:
                    best_score = window_score
                    best_idx = i
            for j in range(best_idx, best_idx + duration_days):
                target_indices.append(j)

        # Aggregate weather for target window (using worst values for safety)
        target_days = [recommendations[idx] for idx in target_indices]
        aggregated_min_temp = min(d["details"]["temp_min"] for d in target_days)
        aggregated_max_temp = max(d["details"]["temp_max"] for d in target_days)
        aggregated_max_wind = max(d["details"]["wind_ms"] for d in target_days)
        aggregated_total_rain = sum(d["details"]["rain_mm"] for d in target_days)
        
        worst_day = min(target_days, key=lambda x: x["score"])
        
        result = {
            "status": "success",
            "target_date_range": f"{target_days[0]['date']} to {target_days[-1]['date']}" if len(target_days) > 1 else target_days[0]['date'],
            "duration_days": len(target_days),
            "scenarios": {
                "best": {
                    "name": f"最佳情景 (基于周期内最差预测)",
                    "weather": "风清气朗",
                    "temp_c": f"{aggregated_min_temp}°C~{aggregated_max_temp}°C",
                    "temp_val": (aggregated_min_temp + aggregated_max_temp) / 2,
                    "wind_ms": max(2, aggregated_max_wind - 2),
                    "rain_mm": 0
                },
                "median": {
                    "name": "中位情景 (周期内平均/典型)",
                    "weather": worst_day["details"]["msg"],
                    "temp_c": f"{aggregated_min_temp}°C~{aggregated_max_temp}°C",
                    "temp_val": (aggregated_min_temp + aggregated_max_temp) / 2,
                    "wind_ms": aggregated_max_wind,
                    "rain_mm": aggregated_total_rain / len(target_days)
                },
                "worst": {
                    "name": "最坏情景 (极端叠加)",
                    "weather": "极端风雨/阵风",
                    "temp_c": "剧降 5-8°C",
                    "temp_val": (aggregated_min_temp + aggregated_max_temp) / 2 - 5,
                    "wind_ms": aggregated_max_wind + 8,
                    "rain_mm": aggregated_total_rain + 15
                }
            }
        }
        
        if show_top_dates:
            result["top_dates"] = recommendations[:3]
            
        return result
