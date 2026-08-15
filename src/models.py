"""Data models, airport presets, and math utilities for the Flight Tracker TUI."""

import math
import re
from dataclasses import dataclass, field
from typing import List, Tuple, Optional, Dict


@dataclass
class Airport:
    code: str
    name: str
    city: str
    country: str
    latitude: float
    longitude: float


PRESET_AIRPORTS: Dict[str, Airport] = {
    # United States & Canada
    "JFK": Airport("JFK", "John F. Kennedy Intl", "New York", "USA", 40.6413, -73.7781),
    "LGA": Airport("LGA", "LaGuardia Airport", "New York", "USA", 40.7769, -73.8740),
    "EWR": Airport("EWR", "Newark Liberty Intl", "Newark", "USA", 40.6895, -74.1745),
    "LAX": Airport("LAX", "Los Angeles Intl", "Los Angeles", "USA", 33.9416, -118.4085),
    "SFO": Airport("SFO", "San Francisco Intl", "San Francisco", "USA", 37.6213, -122.3790),
    "SAN": Airport("SAN", "San Diego Intl", "San Diego", "USA", 32.7338, -117.1933),
    "SEA": Airport("SEA", "Seattle-Tacoma Intl", "Seattle", "USA", 47.4502, -122.3088),
    "PDX": Airport("PDX", "Portland Intl", "Portland", "USA", 45.5898, -122.5951),
    "ORD": Airport("ORD", "O'Hare Intl", "Chicago", "USA", 41.9742, -87.9073),
    "MDW": Airport("MDW", "Chicago Midway", "Chicago", "USA", 41.7868, -87.7522),
    "DFW": Airport("DFW", "Dallas/Fort Worth Intl", "Dallas", "USA", 32.8998, -97.0403),
    "IAH": Airport("IAH", "George Bush Intercontinental", "Houston", "USA", 29.9902, -95.3368),
    "ATL": Airport("ATL", "Hartsfield-Jackson Atlanta", "Atlanta", "USA", 33.6407, -84.4277),
    "MIA": Airport("MIA", "Miami Intl", "Miami", "USA", 25.7959, -80.2870),
    "FLL": Airport("FLL", "Fort Lauderdale-Hollywood", "Fort Lauderdale", "USA", 26.0742, -80.1506),
    "MCO": Airport("MCO", "Orlando Intl", "Orlando", "USA", 28.4312, -81.3081),
    "BOS": Airport("BOS", "Boston Logan Intl", "Boston", "USA", 42.3656, -71.0096),
    "PHL": Airport("PHL", "Philadelphia Intl", "Philadelphia", "USA", 39.8744, -75.2424),
    "DCA": Airport("DCA", "Ronald Reagan Washington National", "Washington D.C.", "USA", 38.8512, -77.0402),
    "IAD": Airport("IAD", "Washington Dulles Intl", "Washington D.C.", "USA", 38.9531, -77.4565),
    "BWI": Airport("BWI", "Baltimore/Washington Intl", "Baltimore", "USA", 39.1774, -76.6684),
    "DEN": Airport("DEN", "Denver Intl", "Denver", "USA", 39.8561, -104.6737),
    "SLC": Airport("SLC", "Salt Lake City Intl", "Salt Lake City", "USA", 40.7899, -111.9791),
    "PHX": Airport("PHX", "Phoenix Sky Harbor", "Phoenix", "USA", 33.4352, -112.0101),
    "LAS": Airport("LAS", "Harry Reid Intl", "Las Vegas", "USA", 36.0840, -115.1537),
    "MSP": Airport("MSP", "Minneapolis-Saint Paul", "Minneapolis", "USA", 44.8848, -93.2223),
    "DTW": Airport("DTW", "Detroit Metropolitan", "Detroit", "USA", 42.2162, -83.3554),
    "CLT": Airport("CLT", "Charlotte Douglas", "Charlotte", "USA", 35.2140, -80.9431),
    "RDU": Airport("RDU", "Raleigh-Durham Intl", "Raleigh", "USA", 35.8776, -78.7875),
    "HNL": Airport("HNL", "Daniel K. Inouye Intl", "Honolulu", "USA", 21.3187, -157.9224),
    "ANC": Airport("ANC", "Ted Stevens Anchorage", "Anchorage", "USA", 61.1744, -149.9963),
    "YYZ": Airport("YYZ", "Toronto Pearson Intl", "Toronto", "Canada", 43.6777, -79.6248),
    "YVR": Airport("YVR", "Vancouver Intl", "Vancouver", "Canada", 49.1967, -123.1815),
    "YUL": Airport("YUL", "Montréal-Trudeau Intl", "Montreal", "Canada", 45.4657, -73.7455),

    # Europe
    "LHR": Airport("LHR", "Heathrow Airport", "London", "UK", 51.4700, -0.4543),
    "LGW": Airport("LGW", "Gatwick Airport", "London", "UK", 51.1537, -0.1821),
    "STN": Airport("STN", "Stansted Airport", "London", "UK", 51.8860, 0.2389),
    "MAN": Airport("MAN", "Manchester Airport", "Manchester", "UK", 53.3537, -2.2750),
    "EDI": Airport("EDI", "Edinburgh Airport", "Edinburgh", "UK", 55.9500, -3.3725),
    "CDG": Airport("CDG", "Charles de Gaulle", "Paris", "France", 49.0097, 2.5479),
    "ORY": Airport("ORY", "Paris Orly", "Paris", "France", 48.7262, 2.3652),
    "FRA": Airport("FRA", "Frankfurt Airport", "Frankfurt", "Germany", 50.0379, 8.5622),
    "MUC": Airport("MUC", "Munich Airport", "Munich", "Germany", 48.3537, 11.7860),
    "BER": Airport("BER", "Berlin Brandenburg", "Berlin", "Germany", 52.3667, 13.5033),
    "AMS": Airport("AMS", "Amsterdam Schiphol", "Amsterdam", "Netherlands", 52.3105, 4.7683),
    "ZRH": Airport("ZRH", "Zurich Airport", "Zurich", "Switzerland", 47.4582, 8.5555),
    "VIE": Airport("VIE", "Vienna Intl", "Vienna", "Austria", 48.1103, 16.5697),
    "BCN": Airport("BCN", "Barcelona-El Prat", "Barcelona", "Spain", 41.2974, 2.0785),
    "MAD": Airport("MAD", "Adolfo Suárez Madrid-Barajas", "Madrid", "Spain", 40.4839, -3.5680),
    "FCO": Airport("FCO", "Rome Fiumicino", "Rome", "Italy", 41.8003, 12.2389),
    "MXP": Airport("MXP", "Milan Malpensa", "Milan", "Italy", 45.6300, 8.7231),
    "IST": Airport("IST", "Istanbul Airport", "Istanbul", "Turkey", 41.2753, 28.7519),
    "ATH": Airport("ATH", "Athens Eleftherios Venizelos", "Athens", "Greece", 37.9364, 23.9472),

    # Middle East & Asia
    "DXB": Airport("DXB", "Dubai Intl", "Dubai", "UAE", 25.2532, 55.3657),
    "AUH": Airport("AUH", "Zayed Intl", "Abu Dhabi", "UAE", 24.4330, 54.6511),
    "DOH": Airport("DOH", "Hamad Intl", "Doha", "Qatar", 25.2731, 51.6081),
    "JED": Airport("JED", "King Abdulaziz Intl", "Jeddah", "Saudi Arabia", 21.6796, 39.1565),
    "BOM": Airport("BOM", "Chhatrapati Shivaji Maharaj", "Mumbai", "India", 19.0896, 72.8656),
    "DEL": Airport("DEL", "Indira Gandhi Intl", "New Delhi", "India", 28.5562, 77.1000),
    "SIN": Airport("SIN", "Singapore Changi", "Singapore", "Singapore", 1.3644, 103.9915),
    "BKK": Airport("BKK", "Suvarnabhumi Airport", "Bangkok", "Thailand", 13.6900, 100.7501),
    "KUL": Airport("KUL", "Kuala Lumpur Intl", "Kuala Lumpur", "Malaysia", 2.7456, 101.7099),
    "HKG": Airport("HKG", "Hong Kong Intl", "Hong Kong", "Hong Kong", 22.3080, 113.9185),
    "TPE": Airport("TPE", "Taiwan Taoyuan Intl", "Taipei", "Taiwan", 25.0797, 121.2342),
    "HND": Airport("HND", "Haneda Airport", "Tokyo", "Japan", 35.5494, 139.7798),
    "NRT": Airport("NRT", "Narita Intl", "Tokyo", "Japan", 35.7720, 140.3929),
    "KIX": Airport("KIX", "Kansai Intl", "Osaka", "Japan", 34.4347, 135.2442),
    "ICN": Airport("ICN", "Incheon Intl", "Seoul", "South Korea", 37.4602, 126.4407),
    "PEK": Airport("PEK", "Beijing Capital Intl", "Beijing", "China", 40.0799, 116.6031),
    "PVG": Airport("PVG", "Shanghai Pudong Intl", "Shanghai", "China", 31.1443, 121.8083),

    # Australia, Latin America & Africa
    "SYD": Airport("SYD", "Sydney Kingsford Smith", "Sydney", "Australia", -33.9399, 151.1753),
    "MEL": Airport("MEL", "Melbourne Airport", "Melbourne", "Australia", -37.6690, 144.8410),
    "BNE": Airport("BNE", "Brisbane Airport", "Brisbane", "Australia", -27.3842, 153.1175),
    "PER": Airport("PER", "Perth Airport", "Perth", "Australia", -31.9403, 115.9668),
    "AKL": Airport("AKL", "Auckland Airport", "Auckland", "New Zealand", -37.0082, 174.7850),
    "MEX": Airport("MEX", "Mexico City International", "Mexico City", "Mexico", 19.4363, -99.0721),
    "CUN": Airport("CUN", "Cancún International", "Cancun", "Mexico", 21.0365, -86.8771),
    "GRU": Airport("GRU", "São Paulo/Guarulhos Intl", "Sao Paulo", "Brazil", -23.4356, -46.4731),
    "EZE": Airport("EZE", "Ministro Pistarini Intl", "Buenos Aires", "Argentina", -34.8222, -58.5358),
    "JNB": Airport("JNB", "O. R. Tambo Intl", "Johannesburg", "South Africa", -26.1367, 28.2411),
    "CAI": Airport("CAI", "Cairo Intl", "Cairo", "Egypt", 30.1219, 31.4056),
}


def search_airports(query: str) -> List[Airport]:
    """Search airports by code, name, city, country, or custom Lat/Lon string."""
    q = query.strip()
    if not q:
        return list(PRESET_AIRPORTS.values())

    # Check for Lat, Lon coordinate format (e.g. 40.71, -74.00)
    coord_match = re.match(r"^([+-]?\d+(?:\.\d+)?)\s*,\s*([+-]?\d+(?:\.\d+)?)$", q)
    if coord_match:
        try:
            lat = float(coord_match.group(1))
            lon = float(coord_match.group(2))
            custom_ap = Airport(
                code="CUSTOM",
                name=f"Custom Point ({lat:.2f}, {lon:.2f})",
                city="User Target",
                country="Coordinates",
                latitude=lat,
                longitude=lon
            )
            return [custom_ap] + list(PRESET_AIRPORTS.values())
        except ValueError:
            pass

    q_upper = q.upper()
    results = []
    for ap in PRESET_AIRPORTS.values():
        if (q_upper in ap.code.upper() or
            q_upper in ap.name.upper() or
            q_upper in ap.city.upper() or
            q_upper in ap.country.upper()):
            results.append(ap)
    return results


@dataclass
class Aircraft:
    icao24: str
    callsign: str
    latitude: float
    longitude: float
    altitude_ft: float
    ground_speed_kts: float
    heading_deg: float
    vertical_rate_fpm: float = 0.0
    origin_country: str = "Unknown"
    squawk: str = "N/A"
    on_ground: bool = False
    distance_km: float = 0.0
    bearing_deg: float = 0.0
    track_history: List[Tuple[float, float]] = field(default_factory=list)

    def update_position(self, lat: float, lon: float, alt_ft: float, speed_kts: float, heading: float, vert_rate: float = 0.0):
        self.latitude = lat
        self.longitude = lon
        self.altitude_ft = alt_ft
        self.ground_speed_kts = speed_kts
        self.heading_deg = heading
        self.vertical_rate_fpm = vert_rate
        
        # Keep up to 15 historical trail positions
        self.track_history.append((lat, lon))
        if len(self.track_history) > 15:
            self.track_history.pop(0)


def haversine_distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate the great circle distance between two points on the earth in km."""
    R = 6371.0  # Earth radius in kilometers
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat / 2.0) ** 2 +
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
         math.sin(dlon / 2.0) ** 2)
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    return R * c


def calculate_bearing_deg(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate compass bearing from point 1 to point 2 in degrees [0, 360)."""
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dlambda = math.radians(lon2 - lon1)
    y = math.sin(dlambda) * math.cos(phi2)
    x = math.cos(phi1) * math.sin(phi2) - math.sin(phi1) * math.cos(phi2) * math.cos(dlambda)
    theta = math.atan2(y, x)
    bearing = (math.degrees(theta) + 360.0) % 360.0
    return bearing


def heading_to_arrow(heading: float) -> str:
    """Convert heading angle in degrees to a 8-directional Unicode arrow."""
    h = (heading % 360.0)
    if 337.5 <= h or h < 22.5:
        return "↑"
    elif 22.5 <= h < 67.5:
        return "↗"
    elif 67.5 <= h < 112.5:
        return "→"
    elif 112.5 <= h < 157.5:
        return "↘"
    elif 157.5 <= h < 202.5:
        return "↓"
    elif 202.5 <= h < 247.5:
        return "↙"
    elif 247.5 <= h < 292.5:
        return "←"
    else:
        return "↖"


def altitude_color(altitude_ft: float) -> str:
    """Return Hex color string based on altitude tier."""
    if altitude_ft <= 0:
        return "#757575"  # Ground / Grey
    elif altitude_ft < 5000:
        return "#00e676"  # Low Alt - Bright Green
    elif altitude_ft < 18000:
        return "#ffea00"  # Mid Alt - Vivid Yellow
    elif altitude_ft < 33000:
        return "#00e5ff"  # High Alt - Cyan
    else:
        return "#e040fb"  # Cruise/Stratosphere - Purple/Magenta
