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
        actions = []
        
        if wind_ms >= 16:
            hard_triggers.append(f"遭遇 {wind_ms}m/s 强风")
            actions.append("【强制指令】风速达到撤退阈值(≥16m/s)，强制撤退，严禁前往暴露山脊线。")
            
        if evac_time_hrs > 2 and not has_signal:
            hard_triggers.append("无信号且撤离时间 > 2小时")
            actions.append("【强制指令】必须携带PLB/北斗卫星通信设备。")
            
        if rain_mm >= 20:
            if is_high_altitude:
                hard_triggers.append("高海拔强降雨/暴风雪预警")
                actions.append("【强制指令】高反与失温叠加风险极高，必须改期！")
            else:
                hard_triggers.append(f"强降雨 ({rain_mm}mm)")
                actions.append("【强制指令】重点预防湿冷失温与泥石流打滑，严防纯棉衣物，核心路段遇大雨必须停下避险。")
                
        if len(hard_triggers) > 0:
            status = "🔴 触发熔断"
        else:
            if is_high_altitude:
                status = "🟡 关注风险"
                actions.append("高山环境：携带高山抗风帐篷，准备极寒保暖预案。")
            else:
                status = "🟢 正常执行"
                actions.append("低山丘陵环境：无需过度装备（无需高山帐/极地服）。核心重点是防滑、防雨与常规失温预防。")
                
        return {
            "status": status,
            "environment_type": "高山极限" if is_high_altitude else "低海拔/丘陵",
            "hard_triggers": hard_triggers if hard_triggers else ["无触发熔断条件"]
        }
