from typing import Dict, List, Any

class RiskService:
    def calculate_risk(self, route_info: Dict[str, Any], weather_worst: Dict[str, Any]) -> Dict[str, Any]:
        max_ele = route_info.get('max_ele', 0)
        # Default values for safety
        evac_time_hrs = route_info.get('evac_time_hrs', 3)
        has_signal = route_info.get('has_cellular_signal', False)
        
        wind_ms = weather_worst.get('wind_ms', 0)
        rain_mm = weather_worst.get('rain_mm', 0)
        
        is_high_altitude = max_ele >= 2500
        
        hard_triggers = []
        risk_score = 0.0
        
        # 1. 基础海拔风险 (0-20分)
        risk_score += min((max_ele / 3000) * 20, 20)
            
        # 2. 撤离与通信便利度风险 (0-20分)
        if not has_signal:
            risk_score += 10
        risk_score += min((evac_time_hrs / 5) * 10, 10)
            
        # 3. 气象风险 (0-50分)
        risk_score += min((wind_ms / 20) * 25, 25)
        risk_score += min((rain_mm / 30) * 25, 25)
        
        # 4. 高海拔叠加恶劣天气风险 (额外惩罚分)
        if is_high_altitude and (wind_ms >= 10 or rain_mm >= 10):
            risk_score += 15
            
        # 触发严重风险指标的情况
        if wind_ms >= 16:
            hard_triggers.append(f"风速超标 (≥16m/s，当前: {wind_ms}m/s)")
            risk_score = max(risk_score, 90)
            
        if evac_time_hrs > 2 and not has_signal:
            hard_triggers.append(f"无手机信号且撤离时间超过定值(>2h)")
            risk_score = max(risk_score, 60)
            
        if rain_mm >= 20:
            if is_high_altitude:
                hard_triggers.append(f"高海拔强降水 ({rain_mm}mm)")
                risk_score = max(risk_score, 95)
            else:
                hard_triggers.append(f"强降水 ({rain_mm}mm)")
                risk_score = max(risk_score, 75)
                
        # 封顶 100 分
        risk_score = min(risk_score, 100.0)
        
        # 根据分数划定客观评级
        if risk_score >= 80:
            risk_level = "极高风险"
        elif risk_score >= 60:
            risk_level = "高风险"
        elif risk_score >= 30:
            risk_level = "中风险"
        else:
            risk_level = "低风险"
            
        return {
            "risk_score": round(risk_score, 1),
            "risk_level": risk_level,
            "environment_type": "高海拔" if is_high_altitude else "中低海拔线路",
            "hard_triggers": hard_triggers
        }
