import httpx
import math
import os
import urllib.parse
from typing import Dict, Any, List, Tuple

class LogisticsService:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("AMAP_KEY", "d24f3ba4a434d88fa9a53a735904c5e7")

    @staticmethod
    def haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """计算两点间的球面距离，返回单位：公里"""
        R = 6371.0
        phi1, phi2 = math.radians(lat1), math.radians(lat2)
        delta_phi = math.radians(lat2 - lat1)
        delta_lambda = math.radians(lon2 - lon1)
        a = math.sin(delta_phi/2.0)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(delta_lambda/2.0)**2
        return 2 * R * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    async def get_city_by_coords(self, lat: float, lon: float) -> str:
        url = f"https://restapi.amap.com/v3/geocode/regeo?location={lon},{lat}&key={self.api_key}"
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(url, timeout=5.0)
                if response.status_code == 200:
                    data = response.json()
                    if data.get("status") == "1" and data.get("regeocode"):
                        address = data["regeocode"].get("addressComponent", {})
                        city = address.get("city", "")
                        if not isinstance(city, str) or not city:
                            city = address.get("province", "")
                        return str(city) if city else ""
            except Exception as e:
                print(f"Amap Geocode error: {e}")
        return ""

    async def search_local_food(self, city: str) -> List[Dict[str, str]]:
        if not city:
            return []
        
        keywords = "特色美食,当地菜,招牌菜"
        encoded_keywords = urllib.parse.quote(keywords)
        encoded_city = urllib.parse.quote(city)
        url = f"https://restapi.amap.com/v3/place/text?keywords={encoded_keywords}&city={encoded_city}&citylimit=true&types=050000&offset=5&page=1&key={self.api_key}"
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(url, timeout=5.0)
                if response.status_code == 200:
                    data = response.json()
                    if data.get("status") == "1" and data.get("pois"):
                        food_list = []
                        for poi in data["pois"][:5]:
                            food_list.append({
                                "name": poi.get("name", ""),
                                "address": poi.get("address", ""),
                                "type": poi.get("type", "")
                            })
                        return food_list
            except Exception as e:
                print(f"Amap POI error: {e}")
        return []

    async def get_logistics(self, home_coords: Tuple[float, float], start_coords: Tuple[float, float], end_coords: Tuple[float, float] = None) -> Dict[str, Any]:
        home_lat, home_lon = home_coords
        start_lat, start_lon = start_coords
        
        if end_coords is None:
            end_lat, end_lon = start_lat, start_lon
        else:
            end_lat, end_lon = end_coords
        
        straight_dist = self.haversine(home_lat, home_lon, start_lat, start_lon)
        road_dist = straight_dist * 1.3

        drive_hrs = road_dist / 80.0
        bus_hrs = road_dist / 60.0 + 0.5
        train_hrs = (road_dist / 200.0) + 1.5 if road_dist > 100 else None

        transport_options = []
        if train_hrs and train_hrs < drive_hrs:
            transport_options.append(f"高铁+接驳车 {train_hrs:.1f}h (最快)")
        else:
            transport_options.append(f"自驾 {drive_hrs:.1f}h (最快)")
            
        transport_options.append(f"顺风车/拼车 {drive_hrs + 0.5:.1f}h (门到门直达)")

        destination_city = await self.get_city_by_coords(end_lat, end_lon)
        food_suggestions = []
        if destination_city:
            food_list = await self.search_local_food(destination_city)
            if food_list:
                food_suggestions = [f"{f['name']}" for f in food_list]
        
        if not destination_city:
            destination_city = "徒步目的地区域"
        
        if not food_suggestions:
            if 31.0 < end_lat < 32.5 and 119.5 < end_lon < 121.0:
                food_suggestions = ["苏南/浙北特色农家菜", "银鱼三鲜/太湖三白", "当地面条/馄饨"]
            else:
                food_suggestions = ["当地特色农家菜", "热能补充餐饮(面食/粥)", "高蛋白补给(土鸡/牛羊肉)"]

        return {
            "road_dist_km": round(road_dist, 1),
            "destination_city": destination_city,
            "transport_options": transport_options,
            "food_suggestions": food_suggestions
        }
