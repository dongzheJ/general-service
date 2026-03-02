from typing import Dict, Any, List

class LayeringService:
    def recommend(self, weather_worst: Dict[str, Any]) -> Dict[str, Any]:
        temp_c = weather_worst.get('temp_val', 15.0)
        wind_ms = weather_worst.get('wind_ms', 3.0)
        wind_kmh = wind_ms * 3.6
        humidity = weather_worst.get('humidity', 50)
        rain_mm = weather_worst.get('rain_mm', 0)
        uv_index = weather_worst.get('uv_index', 3)
        aqi = weather_worst.get('aqi', 30)
        
        # Wind chill and dynamic feel
        wind_chill_c = temp_c - (wind_ms * 0.8)
        dynamic_feel_c = wind_chill_c + 12.0
        
        # Base Layer
        if humidity > 60 and temp_c < 15:
            base_layer = "美利奴羊毛或优质混纺长袖 (高湿度下羊毛仍能保暖)"
        elif temp_c >= 25:
            base_layer = "轻量速干化纤长袖或运动T恤 (透气排汗优先)"
        else:
            base_layer = "轻量速干化纤长袖 (透气排汗)"
        
        # Outer Layer
        if rain_mm >= 5:
            outer_layer = "防风防雨硬壳冲锋衣 (防雨+防风，强制装备)"
        elif wind_kmh >= 20:
            outer_layer = "防风硬壳或软壳 (防风优先)"
        elif wind_kmh >= 10:
            outer_layer = "防风软壳或超轻皮肤衣"
        else:
            outer_layer = "无需外层" if temp_c >= 25 else "防晒衣或轻薄风衣"
        
        # Static Layer
        if temp_c < 0:
            static_layer = "重装羽绒服 (充绒量>150g)"
        elif temp_c < 10:
            static_layer = "轻中量级羽绒服 或 保暖棉服"
        elif temp_c < 15 and wind_kmh >= 10:
            static_layer = "薄抓绒衣"
        else:
            static_layer = "无需厚保暖层，可带轻薄皮肤衣"
        
        return {
            "feels_like": {
                "forecast_temp_c": temp_c,
                "static_feel_c": round(wind_chill_c, 1),
                "dynamic_feel_c": round(dynamic_feel_c, 1)
            },
            "layering": {
                "base_layer": base_layer,
                "outer_layer": outer_layer,
                "static_layer": static_layer
            }
        }
