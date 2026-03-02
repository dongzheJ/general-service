import math
import re
import xml.etree.ElementTree as ET
from typing import Dict, List, Tuple, Any

class RouteService:
    @staticmethod
    def haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """计算两点间的球面距离，返回单位：米"""
        R = 6371000
        phi1, phi2 = math.radians(lat1), math.radians(lat2)
        delta_phi = math.radians(lat2 - lat1)
        delta_lambda = math.radians(lon2 - lon1)
        a = math.sin(delta_phi/2.0)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(delta_lambda/2.0)**2
        return 2 * R * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    def parse_gpx(self, gpx_content: str, interval_m: float = 1000.0) -> Dict[str, Any]:
        gpx_content = re.sub(r'\sxmlns="[^"]+"', '', gpx_content, count=1)
        
        try:
            root = ET.fromstring(gpx_content)
        except ET.ParseError:
            return {"status": "error", "message": "GPX 解析失败，文件格式可能已损坏"}
        
        raw_points = []
        for trkpt in root.findall(".//trkpt"):
            lat_str = trkpt.get('lat')
            lon_str = trkpt.get('lon')
            if lat_str is None or lon_str is None:
                continue
            lat = float(lat_str)
            lon = float(lon_str)
            ele_elem = trkpt.find("ele")
            ele = float(ele_elem.text) if ele_elem is not None and ele_elem.text is not None else 0.0
            raw_points.append({'lat': lat, 'lon': lon, 'ele': ele})

        if not raw_points:
            return {"status": "error", "message": "未找到轨迹点"}

        # 1. 距离与滑动平均海拔滤波
        total_distance = 0.0
        raw_points[0]['cum_dist'] = 0.0
        
        eles = [p['ele'] for p in raw_points]
        smoothed_eles = []
        
        # 使用 7 点滑动窗口来深度平滑杂波
        window = 7
        for i in range(len(eles)):
            start_idx = max(0, i - window//2)
            end_idx = min(len(eles), i + window//2 + 1)
            avg_ele = sum(eles[start_idx:end_idx]) / (end_idx - start_idx)
            smoothed_eles.append(avg_ele)
            
        total_ascent = 0.0
        # 最大海拔取原始最大值，避免被平滑掉山顶
        max_elevation = max(eles) 
        
        # 使用 3米的爬升生效阈值
        ele_baseline = smoothed_eles[0]
        
        for i in range(1, len(raw_points)):
            p1, p2 = raw_points[i-1], raw_points[i]
            
            dist = self.haversine(p1['lat'], p1['lon'], p2['lat'], p2['lon'])
            total_distance += dist
            p2['cum_dist'] = total_distance
            
            curr_ele = smoothed_eles[i]
            ele_diff = curr_ele - ele_baseline
            if ele_diff > 3.0:  # 超过阈值才算有效爬升
                total_ascent += ele_diff
                ele_baseline = curr_ele
            elif curr_ele < ele_baseline:
                ele_baseline = curr_ele

        # 2. 等距采样 (Linear Interpolation)
        sampled_points = []
        target_dist = 0.0
        idx = 0
        
        if total_distance == 0:
            p = raw_points[0]
            sampled_points.append([p['lon'], p['lat'], p['ele']])
        else:
            while target_dist <= total_distance:
                while idx < len(raw_points) - 1 and raw_points[idx+1]['cum_dist'] < target_dist:
                    idx += 1
                    
                p1 = raw_points[idx]
                if target_dist == p1['cum_dist'] or idx == len(raw_points) - 1:
                    sampled_points.append([p1['lon'], p1['lat'], p1['ele']])
                else:
                    p2 = raw_points[idx+1]
                    segment_dist = p2['cum_dist'] - p1['cum_dist']
                    if segment_dist > 0:
                        ratio = (target_dist - p1['cum_dist']) / segment_dist
                        interp_lon = p1['lon'] + (p2['lon'] - p1['lon']) * ratio
                        interp_lat = p1['lat'] + (p2['lat'] - p1['lat']) * ratio
                        interp_ele = p1['ele'] + (p2['ele'] - p1['ele']) * ratio
                        sampled_points.append([interp_lon, interp_lat, interp_ele])
                    else:
                        sampled_points.append([p1['lon'], p1['lat'], p1['ele']])
                    
                target_dist += interval_m

        return {
            "status": "success",
            "distance": round(total_distance / 1000, 2),
            "ascent": round(total_ascent, 1),
            "max_ele": round(max_elevation, 1),
            "start_coords": (raw_points[0]['lat'], raw_points[0]['lon']),
            "end_coords": (raw_points[-1]['lat'], raw_points[-1]['lon']),
            "geojson": {
                "type": "FeatureCollection",
                "features": [{
                    "type": "Feature",
                    "geometry": {
                        "type": "LineString",
                        "coordinates": sampled_points
                    }
                }]
            }
        }
