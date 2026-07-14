import aiohttp
from typing import Optional, TypedDict, Any, Dict


# 1. Описываем структуру ответа (TypedDict), чтобы IDE понимала ключи
class NominatimAddress(TypedDict, total=False):
    city: str
    town: str
    village: str
    hamlet: str
    municipality: str
    county: str
    state: str
    country: str


class NominatimResponse(TypedDict, total=False):
    address: NominatimAddress
    error: str
    display_name: str


async def get_city_from_coordinates(lat: float, lon: float) -> Optional[str]:
    """
    Определяет город по координатам через Nominatim (OpenStreetMap)
    """
    url = "https://nominatim.openstreetmap.org/reverse"
    params = {
        "lat": lat,
        "lon": lon,
        "format": "json",
        "accept-language": "ru"
    }
    
    headers = {
        "User-Agent": "DatingBot/1.0 (contact@yourbot.com)" 
    }
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params, headers=headers) as response:
                if response.status == 200:
                    # 2. Явно указываем тип для data, чтобы избавиться от Any
                    data: NominatimResponse = await response.json() 
                    
                    # Теперь IDE знает, что внутри data есть ключ 'address'
                    if "address" in data and data["address"]:
                        address: NominatimAddress = data["address"]
                        
                        # Ищем город в разных полях (порядок важен: от большего к меньшему)
                        city = (
                            address.get("city") or
                            address.get("town") or
                            address.get("village") or
                            address.get("hamlet") or
                            address.get("municipality")
                        )
                        
                        return city
    except Exception as e:
        print(f" Ошибка определения города: {e}")
    
    return None


async def get_city_by_ip(ip: Optional[str] = None) -> Optional[str]:
    """
    Альтернативный метод определения города по IP (через ipapi)
    """
    # Формируем URL корректно: если ip=None, запрос идет к корню (определение своего IP)
    url = f"http://ip-api.com/json/{ip or ''}?lang=ru"
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                if response.status == 200:
                    # 3. Для этого API тоже можно описать тип, но для краткости используем Dict
                    data: Dict[str, Any] = await response.json()
                    
                    if data.get("status") == "success":
                        return data.get("city")
    except Exception as e:
        print(f"❌ Ошибка определения города по IP: {e}")
    
    return None