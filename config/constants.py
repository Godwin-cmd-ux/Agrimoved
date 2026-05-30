"""Shared constants for crops, regions, and logistics state."""
CROPS = [
    {'name': 'Maize', 'swahili': 'Mahindi'}, {'name': 'Rice', 'swahili': 'Mchele'},
    {'name': 'Beans', 'swahili': 'Maharage'}, {'name': 'Sunflower', 'swahili': 'Alizeti'},
    {'name': 'Cassava', 'swahili': 'Muhogo'}, {'name': 'Sorghum', 'swahili': 'Mtama'},
    {'name': 'Banana', 'swahili': 'Ndizi'}, {'name': 'Coffee', 'swahili': 'Kahawa'},
]
REGIONS = ['Arusha','Dar es Salaam','Dodoma','Geita','Iringa','Kagera','Katavi','Kigoma','Kilimanjaro','Lindi','Manyara','Mara','Mbeya','Morogoro','Mtwara','Mwanza','Njombe','Pemba North','Pemba South','Pwani','Rukwa','Ruvuma','Shinyanga','Simiyu','Singida','Songwe','Tabora','Tanga','Unguja North','Unguja South','Urban West']
REQUEST_STATUSES = ['Pending', 'Accepted', 'In Transit', 'Delivered', 'Cancelled']
STATUS_FLOW = {'Pending':['Accepted','Cancelled'], 'Accepted':['In Transit','Cancelled'], 'In Transit':['Delivered'], 'Delivered':[], 'Cancelled':[]}
DEMAND_LEVELS = ['Low','Medium','High']
PRICE_TRENDS = ['Falling','Stable','Rising']
