"""Transport and crop pricing helpers."""
def estimate_transport_price(distance_km: float, quantity_text: str) -> float:
    """Estimate transport price from distance and rough quantity text."""
    digits=''.join(ch for ch in quantity_text if ch.isdigit()); factor=1.0 + (min(int(digits), 100) / 200 if digits else 0)
    return round(max(25000, distance_km * 1800 * factor), -2)
def profit_estimate(revenue: float, transport_cost: float, storage_cost: float=0) -> dict:
    """Estimate farm-gate profit after logistics costs."""
    profit=float(revenue)-float(transport_cost)-float(storage_cost); margin=(profit/float(revenue)*100) if float(revenue or 0) else 0
    return {'profit_tzs': round(profit, 2), 'margin_percent': round(margin, 2)}
