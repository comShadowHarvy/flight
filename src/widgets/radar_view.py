"""Radar View widget rendering ASCII/Unicode polar air traffic radar canvas."""

import math
from typing import List, Optional, Tuple, Dict
from rich.text import Text
from rich.style import Style
from textual.widget import Widget
from textual.reactive import reactive
from textual.geometry import Size
from src.models import Aircraft, Airport, heading_to_arrow, altitude_color, haversine_distance_km, calculate_bearing_deg


class RadarCanvas(Widget):
    """ASCII / Unicode Air Traffic Radar Display."""

    DEFAULT_CSS = """
    RadarCanvas {
        width: 100%;
        height: 100%;
        background: #090d16;
        color: #00ff66;
        border: heavy #1b2838;
    }
    """

    zoom_radius_km: reactive[float] = reactive(120.0)
    sweep_angle_deg: reactive[float] = reactive(0.0)

    def __init__(self, airport: Airport, **kwargs):
        super().__init__(**kwargs)
        self.airport = airport
        self.aircraft_list: List[Aircraft] = []
        self.selected_icao: Optional[str] = None
        self.hover_icao: Optional[str] = None
        self.sweep_angle_deg = 0.0

    def set_airport(self, airport: Airport):
        self.airport = airport
        self.refresh()

    def update_aircraft(self, aircraft_list: List[Aircraft], selected_icao: Optional[str] = None):
        self.aircraft_list = aircraft_list
        self.selected_icao = selected_icao
        self.sweep_angle_deg = (self.sweep_angle_deg + 12.0) % 360.0
        self.refresh()

    def zoom_in(self):
        if self.zoom_radius_km > 25.0:
            self.zoom_radius_km = max(25.0, self.zoom_radius_km * 0.7)
            self.refresh()

    def zoom_out(self):
        if self.zoom_radius_km < 400.0:
            self.zoom_radius_km = min(400.0, self.zoom_radius_km * 1.4)
            self.refresh()

    def render(self) -> Text:
        w = max(20, self.size.width)
        h = max(10, self.size.height)
        
        cx = w // 2
        cy = h // 2

        # Create screen grid of Rich Text cells
        # Character aspect ratio correction (terminal chars ~ 2:1 height:width)
        aspect = 2.1
        
        # Build 2D buffer of characters and styles
        buffer: List[List[Tuple[str, str]]] = [[(" ", "#090d16") for _ in range(w)] for _ in range(h)]

        max_r_km = self.zoom_radius_km
        scale_x = (cx - 2) / max_r_km  # pixels per km horizontally
        scale_y = (cy - 2) / max_r_km  # pixels per km vertically

        # 1. Draw Radar Range Rings (e.g., 25%, 50%, 75%, 100% of max_radius)
        ring_percents = [0.33, 0.66, 1.0]
        for r_pct in ring_percents:
            r_km = max_r_km * r_pct
            rx = r_km * scale_x * aspect
            ry = r_km * scale_y

            for angle in range(0, 360, 4):
                rad = math.radians(angle)
                px = int(cx + rx * math.sin(rad))
                py = int(cy - ry * math.cos(rad))

                if 0 <= px < w and 0 <= py < h:
                    buffer[py][px] = ("·", "#1b384d")

        # 2. Draw Crosshairs & Cardinal Directions
        for x in range(1, w - 1):
            if buffer[cy][x][0] == " ":
                buffer[cy][x] = ("-", "#132333")
        for y in range(1, h - 1):
            if buffer[y][cx][0] == " ":
                buffer[y][cx] = ("|", "#132333")

        # Cardinal Points Text
        if cy - int(max_r_km * scale_y) >= 0 and cy - int(max_r_km * scale_y) < h:
            py = max(0, cy - int(max_r_km * scale_y))
            buffer[py][cx] = ("N", "#00e5ff")
        if cy + int(max_r_km * scale_y) < h:
            py = min(h - 1, cy + int(max_r_km * scale_y))
            buffer[py][cx] = ("S", "#00e5ff")
        if cx + int(max_r_km * scale_x * aspect) < w:
            px = min(w - 1, cx + int(max_r_km * scale_x * aspect))
            buffer[cy][px] = ("E", "#00e5ff")
        if cx - int(max_r_km * scale_x * aspect) >= 0:
            px = max(0, cx - int(max_r_km * scale_x * aspect))
            buffer[cy][px] = ("W", "#00e5ff")

        # 3. Draw Radar Sweep Line (pulsing visual indicator)
        sweep_rad = math.radians(self.sweep_angle_deg)
        for step in range(1, int(max_r_km * 0.9), 2):
            spx = int(cx + (step * scale_x * aspect) * math.sin(sweep_rad))
            spy = int(cy - (step * scale_y) * math.cos(sweep_rad))
            if 0 <= spx < w and 0 <= spy < h:
                if buffer[spy][spx][0] in [" ", "·", "-", "|"]:
                    buffer[spy][spx] = ("*", "#005533")

        # 4. Center Airport Hub Symbol
        buffer[cy][cx] = ("⨀", "#ffab00")
        code_str = f"[{self.airport.code}]"
        for idx, ch in enumerate(code_str):
            if cx + 2 + idx < w:
                buffer[cy][cx + 2 + idx] = (ch, "#ffab00")

        # 5. Render Aircraft Trail & Position Blips
        for ac in self.aircraft_list:
            # Check distance from airport
            if ac.distance_km > max_r_km * 1.1:
                continue

            # Project polar offset (bearing & distance) to x, y
            bearing_rad = math.radians(ac.bearing_deg)
            dx = ac.distance_km * math.sin(bearing_rad) * scale_x * aspect
            dy = -ac.distance_km * math.cos(bearing_rad) * scale_y

            px = int(cx + dx)
            py = int(cy + dy)

            is_selected = (ac.icao24 == self.selected_icao) or (ac.callsign == self.selected_icao)
            color = "#ff0055" if is_selected else altitude_color(ac.altitude_ft)

            # Draw position trail dots
            for lat_t, lon_t in ac.track_history[:-1]:
                t_dist = haversine_distance_km(self.airport.latitude, self.airport.longitude, lat_t, lon_t)
                t_bearing_deg = calculate_bearing_deg(self.airport.latitude, self.airport.longitude, lat_t, lon_t)
                t_dx = t_dist * math.sin(math.radians(t_bearing_deg)) * scale_x * aspect
                t_dy = -t_dist * math.cos(math.radians(t_bearing_deg)) * scale_y
                tpx, tpy = int(cx + t_dx), int(cy + t_dy)
                if 0 <= tpx < w and 0 <= tpy < h and buffer[tpy][tpx][0] == " ":
                    buffer[tpy][tpx] = ("·", "#37474f")

            # Draw Blip Arrow
            if 0 <= px < w and 0 <= py < h:
                arrow = heading_to_arrow(ac.heading_deg)
                buffer[py][px] = (arrow, color)

                # Draw Callsign label next to blip
                label = f"[{ac.callsign}]" if is_selected else ac.callsign
                lbl_color = "#ffffff" if is_selected else color
                for i, char in enumerate(label):
                    lx = px + 2 + i
                    if 0 <= lx < w and 0 <= py < h:
                        buffer[py][lx] = (char, lbl_color)

        # 6. Top/Bottom Overlay Info Bar
        info_top = f" RADAR: {self.airport.name} ({self.airport.code}) | RANGE: {int(max_r_km)} km | TARGETS: {len(self.aircraft_list)} "
        for i, char in enumerate(info_top):
            if i < w:
                buffer[0][i] = (char, "#00e5ff")

        # Compile Rich Text object line by line
        rich_text = Text()
        for line in buffer:
            for char, color in line:
                rich_text.append(char, style=Style(color=color))
            rich_text.append("\n")

        return rich_text
