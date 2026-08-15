"""Live Flight Data Fetcher connecting to OpenSky Network and ADSB.lol APIs."""

import math
import logging
import requests
from typing import List, Dict, Optional
from src.models import Aircraft, Airport, haversine_distance_km, calculate_bearing_deg

logger = logging.getLogger("FlightFetcher")


class FlightDataFetcher:
    """Fetches real-time ADS-B air traffic data for a target airport radius."""

    def __init__(self, airport: Airport, max_radius_km: float = 150.0):
        self.airport = airport
        self.max_radius_km = max_radius_km
        self.cache: Dict[str, Aircraft] = {}

    def set_airport(self, airport: Airport):
        self.airport = airport
        self.cache.clear()

    def fetch_opensky(self) -> Optional[List[Aircraft]]:
        """Fetch live flight vectors from OpenSky Network REST API."""
        # Convert radius km to lat/lon bounding box (~111 km per deg lat)
        lat_delta = self.max_radius_km / 111.0
        lon_delta = self.max_radius_km / (111.0 * max(0.2, math.cos(math.radians(self.airport.latitude))))
        
        lamin = self.airport.latitude - lat_delta
        lamax = self.airport.latitude + lat_delta
        lomin = self.airport.longitude - lon_delta
        lomax = self.airport.longitude + lon_delta

        url = f"https://opensky-network.org/api/states/all?lamin={lamin:.4f}&lomin={lomin:.4f}&lamax={lamax:.4f}&lomax={lomax:.4f}"
        headers = {"User-Agent": "TerminalFlightTracker/1.0"}

        try:
            resp = requests.get(url, headers=headers, timeout=4.5)
            if resp.status_code != 200:
                logger.warning(f"OpenSky API returned HTTP {resp.status_code}")
                return None

            data = resp.json()
            states = data.get("states")
            if states is None:
                return []

            results: List[Aircraft] = []
            for s in states:
                icao24 = s[0]
                callsign = (s[1] or "").strip() or f"ICAO-{icao24.upper()}"
                country = s[2] or "Unknown"
                lon = s[5]
                lat = s[6]
                baro_alt_m = s[7]
                on_ground = s[8] or False
                velocity_ms = s[9]
                heading = s[10] or 0.0
                vert_rate_ms = s[11]
                squawk = s[14] or "N/A"

                if lat is None or lon is None:
                    continue

                alt_ft = (baro_alt_m * 3.28084) if baro_alt_m is not None else 0.0
                speed_kts = (velocity_ms * 1.94384) if velocity_ms is not None else 0.0
                vert_rate_fpm = (vert_rate_ms * 196.85) if vert_rate_ms is not None else 0.0

                dist = haversine_distance_km(self.airport.latitude, self.airport.longitude, lat, lon)
                bearing = calculate_bearing_deg(self.airport.latitude, self.airport.longitude, lat, lon)

                if icao24 in self.cache:
                    ac = self.cache[icao24]
                    ac.callsign = callsign
                    ac.origin_country = country
                    ac.squawk = squawk
                    ac.on_ground = on_ground
                    ac.distance_km = dist
                    ac.bearing_deg = bearing
                    ac.update_position(lat, lon, alt_ft, speed_kts, heading, vert_rate_fpm)
                else:
                    ac = Aircraft(
                        icao24=icao24,
                        callsign=callsign,
                        latitude=lat,
                        longitude=lon,
                        altitude_ft=alt_ft,
                        ground_speed_kts=speed_kts,
                        heading_deg=heading,
                        vertical_rate_fpm=vert_rate_fpm,
                        origin_country=country,
                        squawk=squawk,
                        on_ground=on_ground,
                        distance_km=dist,
                        bearing_deg=bearing,
                        track_history=[(lat, lon)]
                    )
                    self.cache[icao24] = ac

                results.append(ac)
            return results

        except Exception as e:
            logger.error(f"Error fetching OpenSky data: {e}")
            return None

    def fetch_adsb_lol(self) -> Optional[List[Aircraft]]:
        """Fallback live data fetcher via ADSB.lol API."""
        dist_nmi = int(self.max_radius_km * 0.539957)
        url = f"https://api.adsb.lol/v2/lat/{self.airport.latitude:.4f}/lon/{self.airport.longitude:.4f}/dist/{dist_nmi}"
        headers = {"User-Agent": "TerminalFlightTracker/1.0"}

        try:
            resp = requests.get(url, headers=headers, timeout=4.0)
            if resp.status_code != 200:
                return None

            data = resp.json()
            ac_list = data.get("ac", [])
            results: List[Aircraft] = []

            for item in ac_list:
                icao24 = item.get("hex", "").lower()
                if not icao24:
                    continue
                callsign = (item.get("flight") or "").strip() or f"ICAO-{icao24.upper()}"
                lat = item.get("lat")
                lon = item.get("lon")
                if lat is None or lon is None:
                    continue

                alt_ft = float(item.get("alt_baro") or item.get("alt_geom") or 0.0)
                speed_kts = float(item.get("gs") or 0.0)
                heading = float(item.get("track") or item.get("mag_heading") or 0.0)
                vert_rate_fpm = float(item.get("baro_rate") or 0.0)
                squawk = str(item.get("squawk") or "N/A")

                dist = haversine_distance_km(self.airport.latitude, self.airport.longitude, lat, lon)
                bearing = calculate_bearing_deg(self.airport.latitude, self.airport.longitude, lat, lon)

                if icao24 in self.cache:
                    ac = self.cache[icao24]
                    ac.callsign = callsign
                    ac.squawk = squawk
                    ac.distance_km = dist
                    ac.bearing_deg = bearing
                    ac.update_position(lat, lon, alt_ft, speed_kts, heading, vert_rate_fpm)
                else:
                    ac = Aircraft(
                        icao24=icao24,
                        callsign=callsign,
                        latitude=lat,
                        longitude=lon,
                        altitude_ft=alt_ft,
                        ground_speed_kts=speed_kts,
                        heading_deg=heading,
                        vertical_rate_fpm=vert_rate_fpm,
                        squawk=squawk,
                        distance_km=dist,
                        bearing_deg=bearing,
                        track_history=[(lat, lon)]
                    )
                    self.cache[icao24] = ac
                results.append(ac)
            return results
        except Exception:
            return None

    def get_live_data(self) -> Tuple[List[Aircraft], str]:
        """Attempt OpenSky first, then ADSB.lol. Returns (aircraft_list, source_name)."""
        data = self.fetch_opensky()
        if data is not None and len(data) > 0:
            return data, "OpenSky Network"

        data_lol = self.fetch_adsb_lol()
        if data_lol is not None and len(data_lol) > 0:
            return data_lol, "ADSB.lol API"

        # If cache has recent data, return cached
        if self.cache:
            return list(self.cache.values()), "Cached Feed"

        return [], "Offline"
