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
        
        must_have = [
            "防滑徒步鞋 (泥泞路面必备)",
            "双登山杖 (减轻膝盖压力)",
            "防雨罩与防水袋 (核心装备防潮)",
            "头灯及备用电池"
        ]
        
        is_day_hike = est_moving_time_hrs <= 8.0
        
        if is_day_hike:
            if daily_calories_kcal > 2500:
                must_have.append("高热量路餐 (能量棒/坚果/巧克力等)")
        else:
            if max_ele >= 2500:
                must_have.append("高山抗风帐篷 (抗风>60km/h)")
                must_have.append(f"睡袋 (舒适温标建议 ≤ {temp_c - 5}℃)")
            else:
                must_have.append("可靠的三季帐篷 (普通丘陵防风防雨即可)")
                must_have.append(f"睡袋 (舒适温标建议 ≤ {temp_c - 2}℃)")

        if rain_mm > 0:
            must_have.append("全身防雨硬壳或雨披 (严禁一次性塑料雨衣)")

        return {
            "est_time_hrs": round(est_moving_time_hrs, 1),
            "ration": {
                "daily_water_L": round(daily_water_L, 1),
                "daily_calories_kcal": round(daily_calories_kcal, 0)
            },
            "gear": {
                "must": must_have,
                "optional": ["净水滤水器 (若沿途有溪流)", "备用鞋袜"]
            }
        }
