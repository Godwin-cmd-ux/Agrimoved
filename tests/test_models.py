from services.gps_service import haversine_km
from services.pricing_service import estimate_transport_price, profit_estimate

def test_haversine_distance_between_tanzanian_points():
    distance = haversine_km(-6.163, 35.7516, -6.7924, 39.2083)
    assert 350 < distance < 420

def test_transport_price_has_minimum_and_scales():
    assert estimate_transport_price(1, '1 bag') >= 25000
    assert estimate_transport_price(100, '80 bags') > estimate_transport_price(50, '20 bags')

def test_profit_estimate():
    result = profit_estimate(100000, 20000, 5000)
    assert result['profit_tzs'] == 75000
    assert result['margin_percent'] == 75
