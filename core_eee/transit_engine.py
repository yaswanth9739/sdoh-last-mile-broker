# core_eee/transit_engine.py
import math
import re
import urllib.request
import urllib.parse
import json
from typing import Dict, Any, Tuple, Optional

class TransitAccessibilityEngine:
    """
    Universal Live GPS & Geospatial Transit Engine.
    Handles Markdown formatted notes (* **From:** ..., * **To:** ...),
    abbreviations (M.S., M.G.R.), prose, and OpenStreetMap Geocoding.
    """

    KNOWN_LANDMARKS = {
        "vit chennai": (12.8406, 80.1534),
        "vellore institute of technology": (12.8406, 80.1534),
        "vit": (12.8406, 80.1534),
        "m s central railway station": (13.0827, 80.2707),
        "mgr central railway station": (13.0827, 80.2707),
        "chennai central railway station": (13.0827, 80.2707),
        "central railway station": (13.0827, 80.2707),
        "chennai central": (13.0827, 80.2707),
        "egmore": (13.0826, 80.2619),
        "egmore railway station": (13.0826, 80.2619),
        "tambaram": (12.9249, 80.1275),
        "tambaram railway station": (12.9249, 80.1275),
        "marina beach": (13.0500, 80.2824),
        "guindy": (13.0067, 80.2021),
        "t nagar": (13.0418, 80.2341),
        "velachery": (12.9750, 80.2206),
        "koyambedu": (13.0694, 80.1948),
        "adyar": (13.0012, 80.2565),
        "apollo hospital": (13.0607, 80.2506),
        "rajiv gandhi hospital": (13.0805, 80.2785),
        "mumbai cst": (18.9401, 72.8347),
        "bandra": (19.0596, 72.8295),
        "bangalore majestic": (12.9767, 77.5713),
        "aiims delhi": (28.5672, 77.2100),
        "parkland hospital": (32.7915, -96.8378)
    }

    def clean_text_for_geocoding(self, text: str) -> str:
        cleaned = re.sub(r"[\*#_`\"\'\(\)]+", " ", text)
        cleaned = re.sub(r"[:\-\|]+", " ", cleaned)
        cleaned = re.sub(r"\s+", " ", cleaned).strip()
        # Remove trailing comma or dot
        cleaned = cleaned.rstrip(" ,.")
        return cleaned

    def query_nominatim(self, query: str) -> Optional[Tuple[float, float]]:
        try:
            url = f"https://nominatim.openstreetmap.org/search?q={urllib.parse.quote(query)}&format=json&limit=1"
            req = urllib.request.Request(url, headers={"User-Agent": "SDoH-Universal-GPS-Live/2.0"})
            with urllib.request.urlopen(req, timeout=2.0) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                if data and len(data) > 0:
                    return float(data[0]["lat"]), float(data[0]["lon"])
        except Exception:
            pass
        return None

    def geocode_location(self, raw_name: str) -> Tuple[float, float]:
        cleaned = self.clean_text_for_geocoding(raw_name).lower()
        if not cleaned:
            return (13.0827, 80.2707)

        # Normalize common abbreviations
        cleaned = cleaned.replace("m s ", "").replace("mgr ", "").replace("dr ", "")

        # 1. Check known landmarks
        for k, coords in self.KNOWN_LANDMARKS.items():
            if k in cleaned or cleaned in k:
                return coords

        # 2. Query OpenStreetMap
        coords = self.query_nominatim(cleaned)
        if coords:
            return coords

        # 3. Query with regional context
        coords = self.query_nominatim(f"{cleaned}, Chennai, India")
        if coords:
            return coords

        coords = self.query_nominatim(f"{cleaned}, India")
        if coords:
            return coords

        return (13.0827, 80.2707)

    def haversine_miles(self, coord1: Tuple[float, float], coord2: Tuple[float, float]) -> float:
        lat1, lon1 = coord1
        lat2, lon2 = coord2
        R = 3958.8
        dphi = math.radians(lat2 - lat1)
        dlambda = math.radians(lon2 - lon1)
        a = math.sin(dphi / 2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlambda / 2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        return max(0.8, round(R * c, 2))

    def extract_route_from_note(self, text: str) -> Tuple[str, str]:
        orig = ""
        dest = ""

        # Pattern 1: Separate lines matching * **From:** ... and * **To:** ...
        from_line = re.search(r"(?:from|origin|pickup|source)\s*[:\*_\s]+([^\n\r]+)", text, re.IGNORECASE)
        to_line = re.search(r"(?:to|destination|drop|hospital|home|near)\s*[:\*_\s]+([^\n\r]+)", text, re.IGNORECASE)

        if from_line:
            orig = self.clean_text_for_geocoding(from_line.group(1))
        if to_line:
            dest = self.clean_text_for_geocoding(to_line.group(1))

        # Pattern 2: Inline "from [X] to [Y]"
        if not orig or not dest:
            inline = re.search(r"from\s+[\"'\*]*\s*([^\"'\*\n,]+?)\s*[\"'\*]*\s+to\s+[\"'\*]*\s*([^\"'\*\n\r]+)", text, re.IGNORECASE)
            if inline:
                if not orig:
                    orig = self.clean_text_for_geocoding(inline.group(1))
                if not dest:
                    dest = self.clean_text_for_geocoding(inline.group(2))

        if not orig:
            orig = "VIT Chennai"
        if not dest:
            dest = "Chennai Central Station"

        return orig.strip(), dest.strip()

    def analyze_accessibility(self, patient_zip: str = "75216", note_text: str = "", has_mobility_impairment: bool = True) -> Dict[str, Any]:
        origin_name, dest_name = self.extract_route_from_note(note_text)

        orig_coords = self.geocode_location(origin_name)
        dest_coords = self.geocode_location(dest_name)

        dist_miles = self.haversine_miles(orig_coords, dest_coords)
        dist_km = round(dist_miles * 1.60934, 1)

        # Walking (2.4 mph / 3.8 km/h)
        walk_time_mins = round((dist_miles / 2.4) * 60, 1)

        # Public bus transit model
        if dist_miles >= 15.0:
            bus_transfers = 2
            wait_time = 30.0
            bus_speed = 13.0
            tdi = 10.0
            tier = "Extreme Transit Impedance (Tier 3)"
        elif dist_miles >= 6.0:
            bus_transfers = 1
            wait_time = 22.0
            bus_speed = 12.0
            tdi = 9.2
            tier = "High Transit Impedance (Tier 2)"
        elif dist_miles >= 3.0:
            bus_transfers = 1
            wait_time = 15.0
            bus_speed = 14.0
            tdi = 6.8
            tier = "Moderate Transit Impedance"
        else:
            bus_transfers = 0
            wait_time = 10.0
            bus_speed = 18.0
            tdi = 3.5
            tier = "Low Friction"

        bus_ride_time = (dist_miles / bus_speed) * 60
        total_bus_time_mins = round(wait_time + bus_ride_time + 10.0, 1)

        # Direct Rideshare / Cab (26 mph / 42 km/h + 5 min pickup)
        rideshare_time_mins = round(5.0 + (dist_miles / 26.0) * 60, 1)
        time_saved = max(8.0, round(total_bus_time_mins - rideshare_time_mins, 1))

        return {
            "origin_name": origin_name.title(),
            "destination_name": dest_name.title(),
            "distance_to_clinic_miles": dist_miles,
            "distance_km": dist_km,
            "transit_desert_tier": tier,
            "transit_desert_index_score": tdi,
            "modalities": {
                "walking": {"est_time_mins": walk_time_mins},
                "public_bus": {"est_time_mins": total_bus_time_mins, "transfers": bus_transfers},
                "medical_rideshare": {"est_time_mins": rideshare_time_mins}
            },
            "time_saved_mins_via_rideshare": time_saved,
            "recommended_service_id": "COMM_TRANS_002" if tdi >= 5.0 else "COMM_TRANS_001"
        }
