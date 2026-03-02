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

        # Aggregate weather for target window
        target_days = [recommendations[idx] for idx in target_indices]
        
        # Best scenario (for hiking): highest min temp, lowest wind, lowest rain across days
        best_temp_min = max(d["details"]["temp_min"] for d in target_days)
        best_temp_max = max(d["details"]["temp_max"] for d in target_days)
        best_wind = min(d["details"]["wind_ms"] for d in target_days)
        best_rain = min(d["details"]["rain_mm"] for d in target_days)
        
        # Worst scenario: lowest min temp, lowest max temp, highest wind, highest rain across days
        worst_temp_min = min(d["details"]["temp_min"] for d in target_days)
        worst_temp_max = min(d["details"]["temp_max"] for d in target_days)
        worst_wind = max(d["details"]["wind_ms"] for d in target_days)
        worst_rain = max(d["details"]["rain_mm"] for d in target_days)
        
        # Median (average of the window)
        avg_temp_min = sum(d["details"]["temp_min"] for d in target_days) / len(target_days)
        avg_temp_max = sum(d["details"]["temp_max"] for d in target_days) / len(target_days)
        avg_wind = sum(d["details"]["wind_ms"] for d in target_days) / len(target_days)
        avg_rain = sum(d["details"]["rain_mm"] for d in target_days) / len(target_days)
        
        def get_weather_desc(rain: float, wind: float) -> str:
            if rain > 10: return "大雨/暴雨"
            elif rain > 0: return f"小雨 {round(rain, 1)}mm"
            elif wind > 10: return "阵风偏大"
            return "风清气朗/多云"

        result = {
            "status": "success",
            "target_date_range": f"{target_days[0]['date']} to {target_days[-1]['date']}" if len(target_days) > 1 else target_days[0]['date'],
            "duration_days": len(target_days),
            "scenarios": {
                "best": {
                    "name": "最佳情景 (周期内最优预测)",
                    "weather": get_weather_desc(best_rain, best_wind),
                    "temp_c": f"{best_temp_min}°C~{best_temp_max}°C",
                    "temp_val": round((best_temp_min + best_temp_max) / 2, 1),
                    "wind_ms": round(best_wind, 1),
                    "rain_mm": round(best_rain, 1)
                },
                "median": {
                    "name": "中位情景 (周期内平均预期)",
                    "weather": get_weather_desc(avg_rain, avg_wind),
                    "temp_c": f"{round(avg_temp_min, 1)}°C~{round(avg_temp_max, 1)}°C",
                    "temp_val": round((avg_temp_min + avg_temp_max) / 2, 1),
                    "wind_ms": round(avg_wind, 1),
                    "rain_mm": round(avg_rain, 1)
                },
                "worst": {
                    "name": "最坏情景 (周期内最差预测)",
                    "weather": get_weather_desc(worst_rain, worst_wind),
                    "temp_c": f"{worst_temp_min}°C~{worst_temp_max}°C",
                    "temp_val": round((worst_temp_min + worst_temp_max) / 2, 1),
                    "wind_ms": round(worst_wind, 1),
                    "rain_mm": round(worst_rain, 1)
                }
            }
        }
        
        if show_top_dates:
            result["top_dates"] = recommendations[:3]
            
        return result
