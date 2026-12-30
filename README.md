# Proton Explorer

A lightweight, native Linux desktop application for discovering, browsing and managing Steam Proton prefix locations.

Proton Explorer makes it easy to locate Proton prefixes without manually navigating Steam's `compatdata` directories or looking up Steam AppIDs.

Built with Python and PySide6.

## Features

- Automatic Steam library detection.
- Support for multiple Steam libraries.
- Automatic Proton prefix discovery.
- Steam and non-Steam game support.
- Local Steam artwork and custom game artwork.
- Search by game name or AppID.
- Sortable columns with numeric AppID sorting.
- Resizable game details panel.
- Configured and recorded Proton version detection.
- Asynchronous prefix and compatdata disk usage calculations.
- Quick access to compatdata, Proton prefix and Windows C: drive directories.
- Right-click context menu.
- Copy prefix paths and AppIDs to the clipboard.
- Native Qt appearance with system theme support.

## Privacy and safety

Proton Explorer works entirely offline using locally available Steam metadata.

- No Steam API key required.
- No external artwork services.
- No telemetry.
- No Steam client modifications or injection.
- No automatic modification or deletion of Proton prefixes.

## Requirements

- Linux
- Python 3
- Steam
- PySide6
- vdf
- GNU coreutils

## Installation

### Arch Linux / CachyOS

Install the required system packages:

```bash
sudo pacman -S python python-pip pyside6
```

Clone the repository and enter the project directory.

Create a virtual environment:

```bash
python -m venv --system-site-packages .venv
```

Activate the environment:

**Bash / Zsh**

```bash
source .venv/bin/activate
```

**Fish**

```fish
source .venv/bin/activate.fish
```

Install the remaining dependency:

```bash
pip install vdf
```

### Other Linux distributions

Create a Python virtual environment and install the dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Distribution-specific Qt dependencies may also be required.

## Usage

Start Proton Explorer:

```bash
python main.py
```

Select a game to view its Proton prefix information, configured compatibility tool, recorded tool and disk usage.

Double-click a game to open its Proton prefix, or right-click to access additional folder actions.

Click a column header to sort the game list.

## Project structure

```text
Proton-Explorer/
├── main.py
├── requirements.txt
├── README.md
├── assets/
├── core/
│   ├── __init__.py
│   ├── steam.py
│   ├── prefixes.py
│   ├── shortcuts.py
│   ├── artwork.py
│   ├── proton.py
│   └── storage.py
└── ui/
    ├── __init__.py
    ├── main_window.py
    ├── details_panel.py
    └── workers.py
```

## Known limitations

- Only games with an existing Proton prefix are displayed.
- Prefixes without matching local Steam metadata are displayed as unidentified.
- Deleted non-Steam shortcuts may no longer be identifiable.
- Artwork availability depends on Steam's local cache and custom artwork.
- Recorded Proton information may be unavailable for some prefixes.
- Disk usage calculations may take longer for large prefixes.

## Development status

Proton Explorer is currently under active development.

Planned improvements include:

- Desktop application integration.
- Application packaging.
- Improved distribution support.

## Disclaimer

Proton Explorer is an independent project and is not affiliated with Valve, Steam or the Proton project.
