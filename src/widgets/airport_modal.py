"""Airport Selector Modal screen with live airport search and custom location input."""

from typing import Dict
from textual.screen import ModalScreen
from textual.widgets import OptionList, Input, Label
from textual.widgets.option_list import Option
from textual.containers import Container
from textual.binding import Binding
from src.models import PRESET_AIRPORTS, Airport, search_airports


class AirportSelectModal(ModalScreen[Airport]):
    """Modal screen with searchable airport database and custom Lat/Lon coordinate support."""

    BINDINGS = [
        Binding("escape", "dismiss_modal", "Cancel"),
    ]

    DEFAULT_CSS = """
    AirportSelectModal {
        align: center middle;
        background: rgba(0, 0, 0, 0.75);
    }
    #modal_container {
        width: 70;
        height: 24;
        background: #0d131f;
        border: heavy #00e5ff;
        padding: 1 2;
    }
    #modal_title {
        text-align: center;
        text-style: bold;
        color: #00e5ff;
        margin-bottom: 1;
    }
    #ap_search_input {
        width: 100%;
        height: 3;
        background: #141f33;
        color: #ffffff;
        border: heavy #00e5ff;
        margin-bottom: 1;
    }
    OptionList {
        background: #141f33;
        color: #ffffff;
        border: solid #1b2838;
        height: 14;
    }
    """

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.airport_map: Dict[str, Airport] = {}

    def compose(self):
        with Container(id="modal_container"):
            yield Label("✈ SEARCH & SELECT AIRPORT HUB", id="modal_title")
            yield Input(placeholder="🔍 Type city, code, airport name, or lat,lon...", id="ap_search_input")
            yield OptionList(id="airport_list")

    def on_mount(self) -> None:
        self._populate_options("")

    def _populate_options(self, query: str):
        opt_list = self.query_one("#airport_list", OptionList)
        opt_list.clear_options()
        self.airport_map.clear()

        results = search_airports(query)
        options = []
        for idx, ap in enumerate(results):
            key = f"ap_{idx}_{ap.code}"
            self.airport_map[key] = ap
            options.append(Option(f"{ap.code:<5} | {ap.name} ({ap.city}, {ap.country})", id=key))

        opt_list.add_options(options)

    def on_input_changed(self, event: Input.Changed) -> None:
        if event.input.id == "ap_search_input":
            self._populate_options(event.value)

    def on_input_submitted(self, event: Input.Submitted) -> None:
        if event.input.id == "ap_search_input":
            opt_list = self.query_one("#airport_list", OptionList)
            if self.airport_map:
                # Select top result
                top_key = list(self.airport_map.keys())[0]
                self.dismiss(self.airport_map[top_key])

    def on_option_list_option_selected(self, event: OptionList.OptionSelected) -> None:
        key = str(event.option.id)
        if key in self.airport_map:
            self.dismiss(self.airport_map[key])

    def action_dismiss_modal(self) -> None:
        self.dismiss(None)
