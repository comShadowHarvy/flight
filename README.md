# ✈ Terminal Flight Tracker TUI

An interactive, feature-rich **Terminal User Interface (TUI)** flight tracker and polar air traffic radar application built with Python, [`Textual`](https://textual.textualize.io/), and [`Rich`](https://rich.readthedocs.io/).

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Textual](https://img.shields.io/badge/TUI-Textual-green)
![License](https://img.shields.io/badge/License-MIT-purple)

---

## 🌟 Key Features

- **📡 Interactive Polar Radar View**: Real-time ASCII/Unicode polar radar canvas displaying directional blips (`↑`, `↗`, `→`, `↘`, `↓`, `↙`, `←`, `↖`), distance range rings, cardinal direction grid, and animated sweep indicator.
- **🎨 Altitude Tier Colors**:
  - `Green`: Low altitude / Approach (< 5,000 ft)
  - `Yellow`: Mid altitude (5,000 – 18,000 ft)
  - `Cyan`: High altitude (18,000 – 33,000 ft)
  - `Magenta`: Cruise altitude (> 33,000 ft)
- **✈ Flight Search & Target Locking**: Search and lock any flight callsign or ICAO hex code (e.g. `AAL104`, `BAW178`) to view real-time telemetry, altitude & speed sparkbars, climb/descent rate, distance, and compass bearing.
- **📊 Sortable Air Traffic Table**: Live updating table listing all detected aircraft sorted by proximity to the radar center point.
- **🌐 Dual Data Engines**: Real-time integration with **OpenSky Network REST API** & **ADSB.lol API**, with automatic fallback to a built-in **Radar Airspace Simulator**.
- **🛫 Airport Search & Custom Location Hub**: Search 80+ global & regional airports by name, city, or airport code, or input custom latitude and longitude coordinates (`lat, lon`).

---

## 🚀 Quick Start

### Installation

```bash
git clone https://github.com/comShadowHarvy/flight.git
cd flight

# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Usage

```bash
# Launch app (Default: JFK Airport in Simulator Mode)
python3 main.py

# Launch live ADS-B mode at London Heathrow (LHR)
python3 main.py --airport LHR --live

# Track a specific callsign on startup
python3 main.py --flight AAL104

# Launch at custom location or airport preset in offline simulation mode
python3 main.py --airport LAX --sim
```

---

## ⌨️ Keyboard Controls

| Key | Action |
|---|---|
| `+` / `=` | Zoom Radar Range In |
| `-` | Zoom Radar Range Out |
| `S` | Toggle Live ADS-B API / Simulator Mode |
| `A` | Open Airport Search & Selection Modal |
| `C` | Clear Target Flight Lock |
| `R` | Force Data Refresh |
| `Tab` | Cycle UI Focus (Search Bar, Radar Canvas, Flight Table) |
| `Q` | Quit Application |

---

## 🧪 Testing

Run the automated unittest suite:

```bash
python3 -m unittest discover -s tests
```

---

## 📜 License

MIT License.
