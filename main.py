#!/usr/bin/env python3
"""
Terminal Flight Tracker TUI Launcher
"""

import sys
import argparse
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).parent.resolve()))

from src.models import PRESET_AIRPORTS
from src.app import FlightTrackerApp


def main():
    parser = argparse.ArgumentParser(
        description="Terminal Flight Tracker - Realtime ADS-B Air Traffic Radar & Flight Tracking TUI"
    )
    parser.add_argument(
        "-a", "--airport",
        default="JFK",
        choices=list(PRESET_AIRPORTS.keys()),
        help="Initial airport radar center (default: JFK)"
    )
    parser.add_argument(
        "-s", "--sim",
        action="store_true",
        help="Force Radar Simulator mode (offline/demo)"
    )
    parser.add_argument(
        "-l", "--live",
        action="store_true",
        help="Force Live OpenSky Network ADS-B API mode"
    )
    parser.add_argument(
        "-f", "--flight",
        type=str,
        default=None,
        help="Callsign or ICAO24 of flight to track on launch (e.g. AAL104)"
    )
    parser.add_argument(
        "--test-run",
        action="store_true",
        help="Headless test run verification mode"
    )

    args = parser.parse_args()

    use_sim = True if args.sim else (False if args.live else True)

    if args.test_run:
        print("Executing headless TUI smoke test...")
        app = FlightTrackerApp(airport_code=args.airport, force_sim=use_sim)
        # Smoke test components instantiation
        assert app.airport.code == args.airport
        assert len(app.simulator.aircraft_dict) > 0
        print("Smoke test successful! App initialized clean.")
        sys.exit(0)

    app = FlightTrackerApp(airport_code=args.airport, force_sim=use_sim)
    if args.flight:
        app.selected_icao = args.flight.upper()

    app.run()


if __name__ == "__main__":
    main()
