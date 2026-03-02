import httpx
import os
import urllib.parse
from typing import Dict, Any, List, Tuple

class LogisticsService:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("AMAP_KEY", "d24f3ba4a434d88fa9a53a735904c5e7")

    async def get_district_adcode(self, lat: float, lon: float) -> Tuple[str, str]:
        """获取经纬度所在的区/县名称和adcode"""
        url = f"https://restapi.amap.com/v3/geocode/regeo?location={lon},{lat}&key={self.api_key}"
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(url, timeout=5.0)
                if response.status_code == 200:
                    data = response.json()
                    if data.get("status") == "1" and data.get("regeocode"):
                        address = data["regeocode"].get("addressComponent", {})
                        adcode = address.get("adcode", "")
                        district = address.get("district", "")
                        if not district:
                            district = address.get("city", "") or address.get("province", "")
                        return adcode, district
            except Exception as e:
                print(f"Amap Geocode error: {e}")
        return "", ""

    async def search_nearby_food(self, lat: float, lon: float, radius: int = 5000) -> List[Dict[str, str]]:
        """周边5公里内美食搜索"""
        keywords = "美食|特色菜|农家菜"
        encoded_keywords = urllib.parse.quote(keywords)
        url = f"https://restapi.amap.com/v3/place/around?key={self.api_key}&location={lon},{lat}&keywords={encoded_keywords}&types=050000&radius={radius}&offset=5&page=1"
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(url, timeout=5.0)
                if response.status_code == 200:
                    data = response.json()
                    if data.get("status") == "1" and data.get("pois"):
                        return [{"name": p.get("name", ""), "address": p.get("address", ""), "distance": p.get("distance", "")} for p in data["pois"][:5]]
            except Exception as e:
                print(f"Amap Around POI error: {e}")
        return []

    async def search_district_food(self, adcode: str) -> List[Dict[str, str]]:
        """区/县内美食搜索"""
        if not adcode:
            return []
        keywords = "特色美食|当地菜|招牌菜"
        encoded_keywords = urllib.parse.quote(keywords)
        url = f"https://restapi.amap.com/v3/place/text?keywords={encoded_keywords}&city={adcode}&citylimit=true&types=050000&offset=5&page=1&key={self.api_key}"
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(url, timeout=5.0)
                if response.status_code == 200:
                    data = response.json()
                    if data.get("status") == "1" and data.get("pois"):
                        return [{"name": p.get("name", ""), "address": p.get("address", "")} for p in data["pois"][:5]]
            except Exception as e:
                print(f"Amap Text POI error: {e}")
        return []

    async def get_logistics(self, end_coords: Tuple[float, float]) -> Dict[str, Any]:
        end_lat, end_lon = end_coords
        
        # 1. 先搜索终点5公里内美食
        nearby_foods = await self.search_nearby_food(end_lat, end_lon, radius=5000)
        
        food_suggestions = []
        search_type = "nearby_5km"
        destination_area = ""
        
        if nearby_foods:
            food_suggestions = [f"{f['name']} ({f.get('distance', '?')}米)" for f in nearby_foods]
        else:
            # 2. 如果5公里内没有，搜索最近的城区(区/县)美食
            adcode, district = await self.get_district_adcode(end_lat, end_lon)
            destination_area = district
            if adcode:
                district_foods = await self.search_district_food(adcode)
                food_suggestions = [f"{f['name']} ({f.get('address', '')})" for f in district_foods]
                search_type = "district"
                
        if not food_suggestions:
            if 31.0 < end_lat < 32.5 and 119.5 < end_lon < 121.0:
                food_suggestions = ["苏南/浙北特色农家菜", "银鱼三鲜/太湖三白", "当地面条/馄饨"]
            else:
                food_suggestions = ["当地特色农家菜", "热能补充餐饮(面食/粥)", "高蛋白补给(土鸡/牛羊肉)"]
            search_type = "fallback"

        return {
            "destination_area": destination_area,
            "search_type": search_type,
            "food_suggestions": food_suggestions
        }
