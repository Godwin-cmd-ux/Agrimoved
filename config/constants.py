"""Shared constants for AgriMove AI."""

CROPS = [
    "Maize",
    "Rice",
    "Beans",
    "Sunflower",
    "Sesame",
    "Cassava",
    "Sorghum",
    "Coffee",
    "Cashew",
]

REGIONS = [
    "Arusha",
    "Dar es Salaam",
    "Dodoma",
    "Geita",
    "Iringa",
    "Kagera",
    "Katavi",
    "Kigoma",
    "Kilimanjaro",
    "Lindi",
    "Manyara",
    "Mara",
    "Mbeya",
    "Morogoro",
    "Mtwara",
    "Mwanza",
    "Njombe",
    "Pemba North",
    "Pemba South",
    "Pwani",
    "Rukwa",
    "Ruvuma",
    "Shinyanga",
    "Simiyu",
    "Singida",
    "Songwe",
    "Tabora",
    "Tanga",
    "Unguja North",
    "Unguja South",
    "Urban West",
]

REQUEST_STATUS_FLOW = {
    "Pending": ["Accepted", "Cancelled"],
    "Accepted": ["In Transit", "Cancelled"],
    "In Transit": ["Delivered"],
    "Delivered": [],
    "Cancelled": [],
}

DEMAND_LEVELS = ["Low", "Medium", "High"]
TRENDS = ["Falling", "Stable", "Rising"]
