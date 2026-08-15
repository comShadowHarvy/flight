"""Unit tests for math calculations, simulator, fetcher parsing, and airport searching."""

import unittest
from src.models import (
    PRESET_AIRPORTS,
    Aircraft,
    search_airports,
    haversine_distance_km,
    calculate_bearing_deg,
    heading_to_arrow,
    altitude_color
)
from src.simulator import RadarSimulator
from src.fetcher import FlightDataFetcher


class TestFlightTracker(unittest.TestCase):

    def test_haversine_distance(self):
        jfk = PRESET_AIRPORTS["JFK"]
        lhr = PRESET_AIRPORTS["LHR"]
        dist = haversine_distance_km(jfk.latitude, jfk.longitude, lhr.latitude, lhr.longitude)
        # Approximate distance JFK to LHR is ~5540 km
        self.assertAlmostEqual(dist, 5540, delta=100)

    def test_bearing_calculation(self):
        # Point A (0,0) to Point B (0, 1) should be East (90 deg)
        bearing = calculate_bearing_deg(0.0, 0.0, 0.0, 1.0)
        self.assertAlmostEqual(bearing, 90.0, delta=1.0)

    def test_heading_arrow_conversion(self):
        self.assertEqual(heading_to_arrow(0), "↑")
        self.assertEqual(heading_to_arrow(90), "→")
        self.assertEqual(heading_to_arrow(180), "↓")
        self.assertEqual(heading_to_arrow(270), "←")

    def test_simulator_movement(self):
        jfk = PRESET_AIRPORTS["JFK"]
        sim = RadarSimulator(jfk, count=10)
        initial_ac = list(sim.aircraft_dict.values())[0]
        
        sim.update(dt=5.0)
        updated_ac = sim.aircraft_dict[initial_ac.icao24]
        # Coordinates or track history should be updated
        self.assertTrue(len(updated_ac.track_history) >= 1)

    def test_altitude_color(self):
        self.assertEqual(altitude_color(3500), "#00e676")   # Low
        self.assertEqual(altitude_color(15000), "#ffea00")  # Mid
        self.assertEqual(altitude_color(30000), "#00e5ff")  # High
        self.assertEqual(altitude_color(36000), "#e040fb")  # Cruise

    def test_search_airports(self):
        # Search by code
        results_sfo = search_airports("SFO")
        self.assertTrue(any(a.code == "SFO" for a in results_sfo))

        # Search by city name
        results_tokyo = search_airports("Tokyo")
        self.assertTrue(any(a.code in ["HND", "NRT"] for a in results_tokyo))

        # Search by custom lat, lon coordinates
        results_coord = search_airports("40.7128, -74.0060")
        self.assertEqual(results_coord[0].code, "CUSTOM")
        self.assertAlmostEqual(results_coord[0].latitude, 40.7128)


if __name__ == "__main__":
    unittest.main()
