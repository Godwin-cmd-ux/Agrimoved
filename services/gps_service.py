"""GPS and distance utilities."""
from math import asin, cos, radians, sin, sqrt
def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate distance between two GPS points in kilometers."""
    radius=6371.0; dlat=radians(lat2-lat1); dlon=radians(lon2-lon1); a=sin(dlat/2)**2 + cos(radians(lat1))*cos(radians(lat2))*sin(dlon/2)**2
    return round(radius * 2 * asin(sqrt(a)), 2)
def estimate_eta_minutes(distance_km: float, average_speed_kmh: float=45.0) -> int:
    """Estimate delivery ETA in minutes."""
    return max(10, int((distance_km / average_speed_kmh) * 60))
