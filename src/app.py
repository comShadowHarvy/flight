"""Main Textual Application for Terminal Flight Tracker."""

import asyncio
from typing import List, Optional
from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical
from textual.widgets import Header, Footer, Input, Button, Static, Label
from textual.binding import Binding
from textual.reactive import reactive

from src.models import PRESET_AIRPORTS, Airport, Aircraft
from src.simulator import RadarSimulator
from src.fetcher import FlightDataFetcher
from src.widgets.radar_view import RadarCanvas
from src.widgets.flight_details import FlightDetailsWidget
from src.widgets.flight_table import FlightTableWidget
from src.widgets.airport_modal import AirportSelectModal


class FlightTrackerApp(App):
    """Terminal Flight Tracker TUI Application."""

    TITLE = "AIR TRAFFIC CONTROL & FLIGHT TRACKER"
    SUB_TITLE = "Terminal Live ADS-B Radar & Telemetry Tracker"

    BINDINGS = [
        Binding("plus,=", "zoom_in", "Zoom In (+)", show=True),
        Binding("minus,-", "zoom_out", "Zoom Out (-)", show=True),
        Binding("s", "toggle_sim", "Toggle Live/Sim", show=True),
        Binding("a", "select_airport", "Select Airport", show=True),
        Binding("c", "clear_target", "Clear Lock", show=True),
        Binding("r", "force_refresh", "Refresh", show=True),
        Binding("q", "quit", "Quit", show=True),
    ]

    CSS = """
    Screen {
        background: #090d16;
        layout: vertical;
    }
    #header_bar {
        height: 3;
        background: #141f33;
        color: #00e5ff;
        padding: 0 1;
        align: left middle;
    }
    #status_label {
        color: #ffea00;
        text-style: bold;
    }
    #control_bar {
        height: 3;
        background: #0d131f;
        padding: 0 1;
        align: left middle;
    }
    #search_input {
        width: 32;
        height: 3;
        border: heavy #00e5ff;
        background: #141f33;
        color: #ffffff;
    }
    .ctrl_btn {
        margin-left: 1;
        height: 3;
        min-width: 14;
        background: #1b2838;
        color: #00e5ff;
        border: heavy #00e5ff;
    }
    #main_container {
        height: 1fr;
        width: 100%;
        layout: horizontal;
    }
    #radar_box {
        width: 60%;
        height: 100%;
    }
    #side_box {
        width: 40%;
        height: 100%;
        layout: vertical;
    }
    #details_container {
        height: 55%;
        width: 100%;
    }
    #table_container {
        height: 45%;
        width: 100%;
    }
    """

    use_simulator: reactive[bool] = reactive(True)
    selected_icao: reactive[Optional[str]] = reactive(None)

    def __init__(self, airport_code: str = "JFK", force_sim: bool = False, **kwargs):
        super().__init__(**kwargs)
        self.airport: Airport = PRESET_AIRPORTS.get(airport_code, PRESET_AIRPORTS["JFK"])
        self.use_simulator = force_sim
        self.simulator = RadarSimulator(self.airport)
        self.fetcher = FlightDataFetcher(self.airport)
        self.current_aircraft: List[Aircraft] = []
        self.is_fetching = False

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        
        with Horizontal(id="control_bar"):
            yield Input(placeholder="🔍 Search / Lock Flight (e.g. AAL104)...", id="search_input")
            yield Button("✈ Airport [A]", id="btn_airport", classes="ctrl_btn")
            yield Button("📡 Live/Sim [S]", id="btn_sim", classes="ctrl_btn")
            yield Button("🔍 Clear [C]", id="btn_clear", classes="ctrl_btn")
            yield Label(self._status_text(), id="status_label")

        with Horizontal(id="main_container"):
            with Container(id="radar_box"):
                yield RadarCanvas(airport=self.airport, id="radar_view")

            with Vertical(id="side_box"):
                with Container(id="details_container"):
                    yield FlightDetailsWidget(id="details_widget")
                with Container(id="table_container"):
                    yield FlightTableWidget(id="table_widget")

        yield Footer()

    def _status_text(self) -> str:
        mode_str = "SIMULATOR MODE" if self.use_simulator else "LIVE ADS-B API"
        return f"  HUB: {self.airport.code} ({self.airport.city}) | MODE: {mode_str}"

    def on_mount(self) -> None:
        self.refresh_timer = self.set_interval(1.2, self._tick_update)
        self.run_worker(self._async_fetch_data)

    def watch_use_simulator(self, old_val: bool, new_val: bool):
        try:
            self.query_one("#status_label", Label).update(self._status_text())
            self.run_worker(self._async_fetch_data)
        except Exception:
            pass

    def watch_selected_icao(self, old_val: Optional[str], new_val: Optional[str]):
        if not self.is_mounted:
            return

        details = self.query_one("#details_widget", FlightDetailsWidget)
        radar = self.query_one("#radar_view", RadarCanvas)

        if not new_val:
            details.update_flight(None)
            radar.selected_icao = None
            return

        # Find target aircraft
        target = next((ac for ac in self.current_aircraft if ac.icao24 == new_val or ac.callsign.upper() == new_val.upper()), None)
        if target:
            details.update_flight(target)
            radar.selected_icao = target.icao24
        else:
            details.update_flight(None)

    def _tick_update(self) -> None:
        if self.use_simulator:
            self.current_aircraft = self.simulator.update(dt=1.2)
            self._update_views()
        else:
            if not self.is_fetching:
                self.run_worker(self._async_fetch_data)

    async def _async_fetch_data(self):
        if self.is_fetching:
            return
        self.is_fetching = True

        try:
            if self.use_simulator:
                self.current_aircraft = self.simulator.update(dt=1.2)
            else:
                # Fetch live data in background thread
                loop = asyncio.get_event_loop()
                data, source = await loop.run_in_executor(None, self.fetcher.get_live_data)
                if data:
                    self.current_aircraft = data
                else:
                    # Fallback to simulator if offline
                    self.current_aircraft = self.simulator.update(dt=1.2)
            self._update_views()
        except Exception as e:
            pass
        finally:
            self.is_fetching = False

    def _update_views(self):
        radar = self.query_one("#radar_view", RadarCanvas)
        table = self.query_one("#table_widget", FlightTableWidget)
        details = self.query_one("#details_widget", FlightDetailsWidget)
        search_input = self.query_one("#search_input", Input)

        filter_str = search_input.value.strip()

        # Update Radar
        radar.update_aircraft(self.current_aircraft, selected_icao=self.selected_icao)

        # Update Table
        table.update_table(self.current_aircraft, filter_query=filter_str)

        # Update Details if selected
        if self.selected_icao:
            target = next((ac for ac in self.current_aircraft if ac.icao24 == self.selected_icao or ac.callsign.upper() == self.selected_icao.upper()), None)
            details.update_flight(target)

    # UI Events & Action Handlers
    def on_input_changed(self, event: Input.Changed) -> None:
        if event.input.id == "search_input":
            val = event.value.strip().upper()
            table = self.query_one("#table_widget", FlightTableWidget)
            table.update_table(self.current_aircraft, filter_query=val)

    def on_input_submitted(self, event: Input.Submitted) -> None:
        if event.input.id == "search_input":
            val = event.value.strip().upper()
            if val:
                target = next((ac for ac in self.current_aircraft if ac.callsign.upper() == val or ac.icao24.upper() == val), None)
                if target:
                    self.selected_icao = target.callsign
                else:
                    self.selected_icao = val

    def on_data_table_row_selected(self, event: DataTable.RowSelected) -> None:
        if event.row_key.value:
            self.selected_icao = str(event.row_key.value)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "btn_airport":
            self.action_select_airport()
        elif event.button.id == "btn_sim":
            self.action_toggle_sim()
        elif event.button.id == "btn_clear":
            self.action_clear_target()

    # Keyboard Action Bindings
    def action_zoom_in(self) -> None:
        self.query_one("#radar_view", RadarCanvas).zoom_in()

    def action_zoom_out(self) -> None:
        self.query_one("#radar_view", RadarCanvas).zoom_out()

    def action_toggle_sim(self) -> None:
        self.use_simulator = not self.use_simulator

    def action_select_airport(self) -> None:
        def set_ap(selected: Optional[Airport]):
            if selected:
                self.airport = selected
                self.simulator.set_airport(selected)
                self.fetcher.set_airport(selected)
                self.query_one("#radar_view", RadarCanvas).set_airport(selected)
                self.query_one("#status_label", Label).update(self._status_text())
                self.run_worker(self._async_fetch_data)

        self.push_screen(AirportSelectModal(), set_ap)

    def action_clear_target(self) -> None:
        self.selected_icao = None
        self.query_one("#search_input", Input).value = ""

    def action_force_refresh(self) -> None:
        self.run_worker(self._async_fetch_data)
