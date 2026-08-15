"""Flight Details panel widget displaying telemetry, speed/altitude gauges, and flight tracking info."""

from typing import Optional
from rich.panel import Panel
from rich.text import Text
from rich.table import Table
from rich.console import RenderableType
from textual.widget import Widget
from src.models import Aircraft, altitude_color, heading_to_arrow


class FlightDetailsWidget(Widget):
    """Telemetry & Detail View for a single tracked flight."""

    DEFAULT_CSS = """
    FlightDetailsWidget {
        width: 100%;
        height: 100%;
        background: #0d131f;
        border: heavy #1b2838;
        padding: 0 1;
    }
    """

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.aircraft: Optional[Aircraft] = None

    def update_flight(self, aircraft: Optional[Aircraft]):
        self.aircraft = aircraft
        self.refresh()

    def _render_bar(self, val: float, max_val: float, width: int = 14, color: str = "#00e5ff") -> str:
        pct = min(1.0, max(0.0, val / max_val))
        filled = int(round(pct * width))
        return f"[{color}]{'█' * filled}{'░' * (width - filled)}[/]"

    def render(self) -> RenderableType:
        if not self.aircraft:
            return Panel(
                Text("\n  Select a flight from the radar or table\n  to track detailed telemetry.\n", style="italic #757575"),
                title="[bold #00e5ff]✈ TRACKED FLIGHT TELEMETRY[/]",
                border_style="#1b2838"
            )

        ac = self.aircraft
        alt_m = ac.altitude_ft * 0.3048
        speed_kmh = ac.ground_speed_kts * 1.852
        alt_clr = altitude_color(ac.altitude_ft)

        # Climb / Descent status indicator
        if ac.vertical_rate_fpm > 100:
            vs_str = f"▲ +{ac.vertical_rate_fpm:,.0f} fpm (Climbing)"
            vs_clr = "#00e676"
        elif ac.vertical_rate_fpm < -100:
            vs_str = f"▼ {ac.vertical_rate_fpm:,.0f} fpm (Descending)"
            vs_clr = "#ff1744"
        else:
            vs_str = "▶ Level Flight (0 fpm)"
            vs_clr = "#757575"

        grid = Table.grid(expand=True, padding=(0, 1))
        grid.add_column(style="bold #90a4ae", justify="left")
        grid.add_column(justify="right")

        grid.add_row("CALLSIGN", f"[bold yellow]{ac.callsign}[/]")
        grid.add_row("ICAO24 HEX", f"[cyan]{ac.icao24.upper()}[/]")
        grid.add_row("COUNTRY", f"[white]{ac.origin_country}[/]")
        grid.add_row("SQUAWK", f"[magenta]{ac.squawk}[/]")
        grid.add_row("STATUS", f"[{'#757575' if ac.on_ground else '#00e676'}]{'ON GROUND' if ac.on_ground else 'IN FLIGHT'}[/]")
        grid.add_row("---", "---")

        # Telemetry Gauges
        alt_bar = self._render_bar(ac.altitude_ft, 45000, color=alt_clr)
        grid.add_row("ALTITUDE", f"[{alt_clr}]{ac.altitude_ft:,.0f} ft[/] ({alt_m:,.0f} m)")
        grid.add_row("", alt_bar)

        speed_bar = self._render_bar(ac.ground_speed_kts, 600, color="#ffea00")
        grid.add_row("SPEED", f"[yellow]{ac.ground_speed_kts:,.0f} kts[/] ({speed_kmh:,.0f} km/h)")
        grid.add_row("", speed_bar)

        grid.add_row("V. RATE", f"[{vs_clr}]{vs_str}[/]")
        grid.add_row("HEADING", f"[white]{heading_to_arrow(ac.heading_deg)} {ac.heading_deg:.0f}°[/]")
        grid.add_row("---", "---")

        # Spatial Position
        grid.add_row("LATITUDE", f"[dim]{ac.latitude:.5f}°[/]")
        grid.add_row("LONGITUDE", f"[dim]{ac.longitude:.5f}°[/]")
        grid.add_row("RANGE", f"[bold #00e5ff]{ac.distance_km:.1f} km[/] ({ac.distance_km * 0.539957:.1f} NM)")
        grid.add_row("BEARING", f"[white]{ac.bearing_deg:.0f}°[/]")

        title_text = f"[bold white]✈ TARGET LOCKED: [/][bold #00e5ff]{ac.callsign}[/]"
        return Panel(
            grid,
            title=title_text,
            subtitle="[dim]Press [bold]C[/] to clear lock[/dim]",
            border_style="#00e5ff" if ac else "#1b2838"
        )
