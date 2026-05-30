"""Market pricing helpers."""

from config.database import get_db, utcnow
from config.constants import CROPS, REGIONS


SWAHILI_NAMES = {
    "Maize": "Mahindi",
    "Rice": "Mchele",
    "Beans": "Maharage",
    "Sunflower": "Alizeti",
    "Sesame": "Ufuta",
    "Cassava": "Muhogo",
    "Sorghum": "Mtama",
    "Coffee": "Kahawa",
    "Cashew": "Korosho",
}


def upsert_price(data):
    """Insert or update a market price."""
    db = get_db()
    db.execute(
        """
        INSERT INTO market_prices (
            crop_name, crop_name_swahili, region, market_name, price,
            price_per_kg_tzs, demand_level, trend, updated_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(crop_name, region, market_name) DO UPDATE SET
            crop_name_swahili = excluded.crop_name_swahili,
            price = excluded.price,
            price_per_kg_tzs = excluded.price_per_kg_tzs,
            demand_level = excluded.demand_level,
            trend = excluded.trend,
            updated_at = excluded.updated_at
        """,
        (
            data["crop_name"],
            data.get("crop_name_swahili") or SWAHILI_NAMES.get(data["crop_name"]),
            data["region"],
            data.get("market_name", "Central Market"),
            float(data["price"]),
            float(data.get("price_per_kg_tzs", data["price"])),
            data.get("demand_level", "Medium"),
            data.get("trend", "Stable"),
            utcnow(),
        ),
    )
    db.commit()


def list_prices(crop_name=None, region=None):
    """List market prices with optional filters."""
    query = "SELECT * FROM market_prices WHERE 1 = 1"
    params = []
    if crop_name:
        query += " AND crop_name = ?"
        params.append(crop_name)
    if region:
        query += " AND region = ?"
        params.append(region)
    query += " ORDER BY region, crop_name"
    return get_db().execute(query, params).fetchall()


def seed_market_prices():
    """Seed representative crop prices for all Tanzanian regions."""
    db = get_db()
    existing = db.execute("SELECT COUNT(*) AS count FROM market_prices").fetchone()["count"]
    if existing:
        return
    for region_index, region in enumerate(REGIONS):
        for crop_index, crop in enumerate(CROPS):
            base_price = 900 + (crop_index * 140) + (region_index % 6) * 35
            upsert_price(
                {
                    "crop_name": crop,
                    "crop_name_swahili": SWAHILI_NAMES.get(crop),
                    "region": region,
                    "market_name": f"{region} Central Market",
                    "price": base_price,
                    "price_per_kg_tzs": base_price,
                    "demand_level": "High" if crop_index % 3 == 0 else "Medium",
                    "trend": "Rising" if region_index % 4 == 0 else "Stable",
                }
            )
