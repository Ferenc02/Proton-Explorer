# Proton Explorer

[Website](https://ferenc02.github.io/Proton-Explorer/) | [Download](https://github.com/Ferenc02/Proton-Explorer/releases/latest)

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

### Arch Linux / CachyOS / EndeavourOS

Download the latest `.pkg.tar.zst` package from the GitHub Releases page.

Install the package:

```bash
sudo pacman -U proton-explorer-0.2.0-1-any.pkg.tar.zst
```

Pacman will resolve the required dependencies from your configured repositories.

Proton Explorer can then be launched from your desktop application menu or from the terminal:

```bash
proton-explorer
```

To uninstall:

```bash
sudo pacman -R proton-explorer
```

### Build the Arch package from source

Clone the repository and enter the project directory.

```bash
sudo pacman -S --needed base-devel python pyside6 python-vdf
cd packaging
makepkg -si
```

### Run directly from source

On Arch-based distributions:

```bash
sudo pacman -S --needed python pyside6 python-vdf
python main.py
```

### Other Linux distributions

Create a Python virtual environment and install the dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

Distribution-specific Qt dependencies may also be required.

Native packaging has been tested on CachyOS. Other distributions have not been verified.

## Usage

Start Proton Explorer from your application menu, or run `proton-explorer` if installed as a native package.

When running from source:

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
├── packaging/
│   ├── PKGBUILD
│   ├── proton-explorer
│   └── proton-explorer.desktop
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

Current version: **0.2.0**

Proton Explorer is under active development.

Native Arch Linux packaging and desktop application integration are available.

## Disclaimer

Proton Explorer is an independent project and is not affiliated with Valve, Steam or the Proton project.
