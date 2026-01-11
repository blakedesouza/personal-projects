# Warehouse Manager

A Flask web application for managing warehouse workers, shifts, and staffing levels in real-time.

## Features

- **Dashboard** - Overview of all warehouses with live staffing status (green/yellow/red indicators)
- **Worker Management** - Track workers, clock in/out, view shift history
- **Smart Auto-Assign** - Automatically assigns workers to understaffed warehouses
- **Shift Tracking** - Live hours counter, overtime warnings (8+ hours)
- **Warehouse Transfer** - Move workers between warehouses without clocking out
- **Bulk Operations** - Clock out multiple workers at once with filtering
- **Simulation Mode** - Watch warehouses fill up in real-time for demo purposes
- **Data Visualization** - Charts showing worker distribution and staffing levels
- **CSV Export** - Export workers and shifts data
- **Dark Mode** - Toggle between light and dark themes
- **Keyboard Shortcuts** - Press `?` to see all shortcuts
- **Undo Support** - Undo last clock in/out/transfer action

## Quick Start

```bash
# Clone and enter directory
git clone <repo-url>
cd PythonManageWarehouses

# Create virtual environment
python -m venv .venv

# Activate (Windows)
.venv\Scripts\activate

# Activate (Mac/Linux)
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the app
python app.py
```

Open http://localhost:5000 in your browser.

## Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `C` | Clock In |
| `O` | Clock Out |
| `T` | Transfer Worker |
| `B` | Bulk Clock Out |
| `D` | Dashboard |
| `W` | Workers List |
| `S` | Start/Stop Simulation |
| `M` | Toggle Dark Mode |
| `Ctrl+Z` | Undo Last Action |
| `?` | Show Help |

## Tech Stack

- **Backend**: Flask, SQLAlchemy, SQLite
- **Frontend**: Vanilla JS, Chart.js
- **Styling**: Custom CSS with CSS variables for theming

## Project Structure

```
PythonManageWarehouses/
├── app.py              # Main Flask application
├── seed.py             # Demo data generator
├── requirements.txt    # Python dependencies
├── static/
│   ├── style.css       # All styles including dark mode
│   └── favicon.svg     # Browser tab icon
└── templates/
    ├── base.html       # Base template with nav, modals, scripts
    ├── dashboard.html  # Main dashboard with charts
    ├── workers.html    # Worker list
    ├── shifts.html     # Shift history
    └── ...             # Other templates
```

## Reset Demo Data

Click "Reset Demo" in the nav or press `R` to regenerate fresh demo data with random workers and shifts.
