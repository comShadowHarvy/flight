"""Radar Airspace Flight Simulator for offline testing & demonstration."""

import math
import random
from typing import List, Dict
from src.models import Aircraft, Airport, haversine_distance_km, calculate_bearing_deg

AIRLINE_PREFIXES = [
    ("AAL", "United States"), ("UAL", "United States"), ("DAL", "United States"),
    ("SWA", "United States"), ("BAW", "United Kingdom"), ("DLH", "Germany"),
    ("AFR", "France"), ("JAL", "Japan"), ("ANA", "Japan"),
    ("QFA", "Australia"), ("UAE", "United Arab Emirates"), ("SIA", "Singapore"),
    ("CPA", "Hong Kong"), ("KLM", "Netherlands"), ("VIR", "United Kingdom")
]


class RadarSimulator:
    """Generates and animates realistic local aircraft traffic for an airport."""

    def __init__(self, airport: Airport, count: int = 22):
        self.airport = airport
        self.aircraft_dict: Dict[str, Aircraft] = {}
        self.target_count = count
        self._init_traffic()

    def _init_traffic(self):
        self.aircraft_dict.clear()
        for i in range(self.target_count):
            ac = self._create_random_aircraft()
            self.aircraft_dict[ac.icao24] = ac

    def _create_random_aircraft(self) -> Aircraft:
        prefix, country = random.choice(AIRLINE_PREFIXES)
        flight_num = random.randint(10, 9999)
        callsign = f"{prefix}{flight_num}"
        icao24 = f"a{random.randint(0x10000, 0xfffff):05x}"
        
        # Position within ~100 km radius of airport
        radius_km = random.uniform(5.0, 140.0)
        bearing = random.uniform(0.0, 360.0)
        
        # Convert radial offset to lat/lon approximation
        lat_offset = (radius_km / 111.0) * math.cos(math.radians(bearing))
        lon_offset = (radius_km / (111.0 * math.cos(math.radians(self.airport.latitude)))) * math.sin(math.radians(bearing))
        
        lat = self.airport.latitude + lat_offset
        lon = self.airport.longitude + lon_offset
        
        # Altitude tiers: Low approach/departure (2000-8000), Mid (12000-22000), Cruise (28000-39000)
        alt_tier = random.choice(["low", "mid", "cruise", "cruise"])
        if alt_tier == "low":
            alt_ft = random.uniform(2000, 8000)
            speed_kts = random.uniform(160, 240)
            vert_rate = random.choice([-800, -500, 0, 700, 1200])
        elif alt_tier == "mid":
            alt_ft = random.uniform(10000, 24000)
            speed_kts = random.uniform(250, 360)
            vert_rate = random.choice([-1000, 0, 0, 1000])
        else:
            alt_ft = random.uniform(28000, 41000)
            speed_kts = random.uniform(420, 520)
            vert_rate = 0.0

        # Heading pointing towards or away or tangential
        heading = (bearing + random.choice([0, 90, 180, 270, random.uniform(-45, 45)])) % 360.0
        squawk = f"{random.randint(1, 7)}{random.randint(0, 7)}{random.randint(0, 7)}{random.randint(0, 7)}"
        
        ac = Aircraft(
            icao24=icao24,
            callsign=callsign,
            latitude=lat,
            longitude=lon,
            altitude_ft=alt_ft,
            ground_speed_kts=speed_kts,
            heading_deg=heading,
            vertical_rate_fpm=vert_rate,
            origin_country=country,
            squawk=squawk,
            on_ground=False
        )
        
        dist = haversine_distance_km(self.airport.latitude, self.airport.longitude, lat, lon)
        ac.distance_km = dist
        ac.bearing_deg = calculate_bearing_deg(self.airport.latitude, self.airport.longitude, lat, lon)
        
        # Initial trail
        ac.track_history = [(lat - 0.005 * math.cos(math.radians(heading)), lon - 0.005 * math.sin(math.radians(heading)))]
        return ac

    def set_airport(self, airport: Airport):
        self.airport = airport
        self._init_traffic()

    def update(self, dt: float = 1.0) -> List[Aircraft]:
        """Update positions of all simulated aircraft by dt seconds."""
        to_remove = []
        for icao, ac in self.aircraft_dict.items():
            # Speed kts to lat/lon movement per second
            # 1 knot = 1.852 km/h = ~0.000514 km/s
            dist_moved_km = (ac.ground_speed_kts * 1.852 / 3600.0) * dt
            
            dlat = (dist_moved_km / 111.0) * math.cos(math.radians(ac.heading_deg))
            dlon = (dist_moved_km / (111.0 * math.cos(math.radians(ac.latitude)))) * math.sin(math.radians(ac.heading_deg))
            
            new_lat = ac.latitude + dlat
            new_lon = ac.longitude + dlon
            
            # Altitude update
            new_alt = ac.altitude_ft + (ac.vertical_rate_fpm / 60.0) * dt
            if new_alt > 43000:
                new_alt = 43000
                ac.vertical_rate_fpm = 0
            elif new_alt < 1500:
                new_alt = 1500
                ac.vertical_rate_fpm = 0

            # Slight heading drift (1% chance to adjust 5 deg)
            new_heading = ac.heading_deg
            if random.random() < 0.05:
                new_heading = (ac.heading_deg + random.choice([-5, 5])) % 360.0

            ac.update_position(
                lat=new_lat,
                lon=new_lon,
                alt_ft=new_alt,
                speed_kts=ac.ground_speed_kts,
                heading=new_heading,
                vert_rate=ac.vertical_rate_fpm
            )
            
            # Recalculate distance & bearing from airport
            ac.distance_km = haversine_distance_km(self.airport.latitude, self.airport.longitude, new_lat, new_lon)
            ac.bearing_deg = calculate_bearing_deg(self.airport.latitude, self.airport.longitude, new_lat, new_lon)
            
            # If aircraft drifted too far (>160 km), flag for respawn
            if ac.distance_km > 180.0:
                to_remove.append(icao)

        # Respawn out-of-bounds aircraft
        for icao in to_remove:
            del self.aircraft_dict[icao]
            new_ac = self._create_random_aircraft()
            self.aircraft_dict[new_ac.icao24] = new_ac

        return list(self.aircraft_dict.values())
