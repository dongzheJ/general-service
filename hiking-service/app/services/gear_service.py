from typing import Dict, Any, List

class GearService:
    def recommend(self, route_info: Dict[str, Any], weather_worst: Dict[str, Any]) -> Dict[str, Any]:
        distance_km = route_info.get('distance', 10.0)
        ascent_m = route_info.get('ascent', 500.0)
        max_ele = route_info.get('max_ele', 300.0)
        
        temp_c = weather_worst.get('temp_val', 15.0)
        rain_mm = weather_worst.get('rain_mm', 0)
        
        est_moving_time_hrs = (distance_km / 5.0) + (ascent_m / 600.0)
        
        water_multiplier = 1.2 if temp_c > 25 else 1.0
        daily_water_L = (0.5 * est_moving_time_hrs * water_multiplier) + 0.5
        
        daily_calories_kcal = 1500 + (300 * est_moving_time_hrs)
        
        # ===== 量化指标计算 =====
        
        # 装备级别
        tent_wind_resistance_kmh = 60 if max_ele >= 2500 else 40
        sleeping_bag_comfort_temp_c = temp_c - 5 if max_ele >= 2500 else temp_c - 2
        
        # 穿衣指数 (Layering Index)
        wind_ms = weather_worst.get('wind_ms', 3.0)
        wind_kmh = wind_ms * 3.6
        humidity = weather_worst.get('humidity', 50)
        
        # 体感温度计算
        wind_chill_c = temp_c - (wind_ms * 0.8)
        dynamic_feel_c = wind_chill_c + 12.0
        
        # 参数化穿衣指标
        base_layer_material = "merino_wool" if (humidity > 60 and temp_c < 15) else "synthetic"
        outer_layer_waterproof_mm = 10000 if rain_mm >= 5 else (5000 if rain_mm > 0 else 0)
        outer_layer_windproof_cfm = 0 if (wind_kmh >= 20 or rain_mm >= 5) else 10
        static_insulation_g = 150 if temp_c < 0 else (80 if temp_c < 10 else 0)

        return {
            "est_time_hrs": round(est_moving_time_hrs, 1),
            "ration": {
                "daily_water_L": round(daily_water_L, 1),
                "daily_calories_kcal": round(daily_calories_kcal, 0)
            },
            "hardware": {
                "sleeping_bag_comfort_temp_c": round(sleeping_bag_comfort_temp_c, 1),
                "tent_wind_resistance_kmh": tent_wind_resistance_kmh,
                "needs_water_filter": True # 可以根据沿途是否有水源外部判断，此处作为一个逻辑项产出
            },
            "clothing": {
                "feels_like": {
                    "forecast_temp_c": temp_c,
                    "static_feel_c": round(wind_chill_c, 1),
                    "dynamic_feel_c": round(dynamic_feel_c, 1)
                },
                "specs": {
                    "base_layer_material": base_layer_material,
                    "outer_layer_waterproof_mm": outer_layer_waterproof_mm,
                    "outer_layer_windproof_cfm": outer_layer_windproof_cfm,
                    "static_insulation_g": static_insulation_g
                }
            }
        }
