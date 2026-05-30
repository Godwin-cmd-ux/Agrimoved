"""GPS and distance utilities."""

from math import asin, cos, radians, sin, sqrt


def haversine_km(lat1, lng1, lat2, lng2):
    """Calculate distance between two GPS points in kilometers."""
    radius_km = 6371.0
    dlat = radians(float(lat2) - float(lat1))
    dlng = radians(float(lng2) - float(lng1))
    a = (
        sin(dlat / 2) ** 2
        + cos(radians(float(lat1)))
        * cos(radians(float(lat2)))
        * sin(dlng / 2) ** 2
    )
    return round(2 * radius_km * asin(sqrt(a)), 2)


def estimate_eta_minutes(distance_km, average_speed_kmh=45):
    """Estimate road ETA from distance and average speed."""
    if not distance_km:
        return None
    return int((float(distance_km) / average_speed_kmh) * 60)
