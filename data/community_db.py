# data/community_db.py
COMMUNITY_SERVICES_DB = [
    {
        "id": "COMM_TRANS_001",
        "name": "Metro Transit Mobility Healthcare Pass",
        "category": "Transportation",
        "z_code": "Z59.82",
        "description": "Subsidized public transit 30-day passes for medical appointment access.",
        "eligibility": {"max_fpl_percent": 200, "covered_zip_codes": ["75216", "75210", "75215", "75224"], "requires_medicaid": False},
        "daily_capacity": 50,
        "available_slots": 22,
        "cost_per_unit_usd": 15.00,
        "intake_endpoint": "/api/v1/metro_mobility/intake"
    },
    {
        "id": "COMM_TRANS_002",
        "name": "CareRide Medical Rideshare Voucher (Uber Health Partner)",
        "category": "Transportation",
        "z_code": "Z59.82",
        "description": "On-demand direct door-to-door rideshare vouchers for chronic care visits in transit deserts.",
        "eligibility": {"max_fpl_percent": 250, "covered_zip_codes": ["75216", "75210", "75215", "75224", "75201"], "requires_medicaid": False},
        "daily_capacity": 25,
        "available_slots": 8,
        "cost_per_unit_usd": 32.50,
        "intake_endpoint": "/api/v1/careride/voucher"
    },
    {
        "id": "COMM_FOOD_001",
        "name": "Heart & Table Medically-Tailored Grocery Delivery",
        "category": "Food Security",
        "z_code": "Z59.4",
        "description": "Bi-weekly doorstep deliveries of low-sodium, diabetic-friendly fresh produce and lean protein.",
        "eligibility": {"max_fpl_percent": 200, "covered_zip_codes": ["75210", "75215", "75216"], "requires_medicaid": False},
        "daily_capacity": 40,
        "available_slots": 14,
        "cost_per_unit_usd": 45.00,
        "intake_endpoint": "/api/v1/heart_table/intake"
    },
    {
        "id": "COMM_FOOD_002",
        "name": "Community Food Pantry Emergency Voucher",
        "category": "Food Security",
        "z_code": "Z59.4",
        "description": "Same-day food pantry access vouchers and staple food box reservation.",
        "eligibility": {"max_fpl_percent": 150, "covered_zip_codes": ["75210", "75215", "75216", "75224"], "requires_medicaid": False},
        "daily_capacity": 100,
        "available_slots": 45,
        "cost_per_unit_usd": 10.00,
        "intake_endpoint": "/api/v1/pantry/voucher"
    },
    {
        "id": "COMM_HOUSE_001",
        "name": "Urban SafeHousing Weatherization & Remediation",
        "category": "Housing Stability",
        "z_code": "Z59.0",
        "description": "Emergency environmental remediation (mold removal, HEPA filtration, HVAC repair) for respiratory patients.",
        "eligibility": {"max_fpl_percent": 180, "covered_zip_codes": ["75215", "75216"], "requires_medicaid": True},
        "daily_capacity": 10,
        "available_slots": 3,
        "cost_per_unit_usd": 120.00,
        "intake_endpoint": "/api/v1/safehousing/remediation"
    },
    {
        "id": "COMM_UTIL_001",
        "name": "Texas Low-Income Home Energy Assistance (LIHEAP)",
        "category": "Utility Insecurity",
        "z_code": "Z59.8",
        "description": "Emergency utility relief to prevent electricity/heating shut-offs for temperature-sensitive medications.",
        "eligibility": {"max_fpl_percent": 150, "covered_zip_codes": ["75210", "75215", "75216", "75224"], "requires_medicaid": False},
        "daily_capacity": 20,
        "available_slots": 6,
        "cost_per_unit_usd": 75.00,
        "intake_endpoint": "/api/v1/liheap/grant"
    }
]
