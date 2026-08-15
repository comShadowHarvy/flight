"""Interactive sortable Data Table for active aircraft list."""

from typing import List, Optional
from textual.widgets import DataTable
from src.models import Aircraft, heading_to_arrow, altitude_color


class FlightTableWidget(DataTable):
    """Sortable & searchable table of detected aircraft."""

    DEFAULT_CSS = """
    FlightTableWidget {
        height: 100%;
        width: 100%;
        background: #0d131f;
        border: heavy #1b2838;
    }
    FlightTableWidget > .datatable--header {
        background: #141f33;
        color: #00e5ff;
        text-style: bold;
    }
    FlightTableWidget > .datatable--cursor {
        background: #005577;
        color: #ffffff;
    }
    """

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.cursor_type = "row"
        self.zebra_stripes = True
        self.aircraft_cache: List[Aircraft] = []
        self.filter_query: str = ""

    def on_mount(self) -> None:
        self.add_column("CALLSIGN", key="callsign")
        self.add_column("ICAO24", key="icao24")
        self.add_column("ALT (FT)", key="alt")
        self.add_column("SPD (KTS)", key="speed")
        self.add_column("HEAD", key="heading")
        self.add_column("DIST (KM)", key="dist")
        self.add_column("BEAR", key="bearing")
        self.add_column("COUNTRY", key="country")

    def update_table(self, aircraft_list: List[Aircraft], filter_query: str = ""):
        self.aircraft_cache = aircraft_list
        self.filter_query = filter_query.upper().strip()

        # Remember selected callsign/key
        selected_key = None
        if self.cursor_row is not None and self.row_count > 0:
            try:
                selected_key = self.get_cell_at((self.cursor_row, 0))
            except Exception:
                selected_key = None

        self.clear()

        # Filter aircraft by query if provided
        filtered = []
        for ac in aircraft_list:
            if not self.filter_query or (self.filter_query in ac.callsign.upper() or self.filter_query in ac.icao24.upper() or self.filter_query in ac.origin_country.upper()):
                filtered.append(ac)

        # Sort by distance
        filtered.sort(key=lambda a: a.distance_km)

        row_to_select = None
        for idx, ac in enumerate(filtered):
            alt_clr = altitude_color(ac.altitude_ft)
            hdg_str = f"{heading_to_arrow(ac.heading_deg)} {ac.heading_deg:.0f}°"
            
            self.add_row(
                f"[bold yellow]{ac.callsign}[/]",
                f"[cyan]{ac.icao24.upper()}[/]",
                f"[{alt_clr}]{ac.altitude_ft:,.0f}[/]",
                f"[yellow]{ac.ground_speed_kts:,.0f}[/]",
                f"[white]{hdg_str}[/]",
                f"[bold #00e5ff]{ac.distance_km:.1f}[/]",
                f"[white]{ac.bearing_deg:.0f}°[/]",
                f"[dim]{ac.origin_country[:12]}[/]",
                key=ac.callsign
            )
            if selected_key and ac.callsign == selected_key:
                row_to_select = idx

        if row_to_select is not None and row_to_select < self.row_count:
            self.move_cursor(row=row_to_select)
