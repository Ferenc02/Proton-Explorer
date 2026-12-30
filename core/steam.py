
from pathlib import Path
import vdf



def find_steam_root():
    candidates = [
        Path.home() / ".local/share/Steam",
        Path.home() / ".steam/steam",
        Path.home() / ".steam/root",
        Path.home() / ".var/app/com.valvesoftware.Steam/.local/share/Steam",
    ]

    for path in candidates:
        if (path / "steamapps").is_dir():
            return path.resolve()

    raise FileNotFoundError("Steam installation not found")


def find_libraries():
    root = find_steam_root()
    libraries = {root}

    config = root / "steamapps/libraryfolders.vdf"

    if config.exists():
        with config.open(encoding="utf-8") as file:
            data = vdf.load(file)

        for entry in data.get("libraryfolders", {}).values():
            if isinstance(entry, dict) and "path" in entry:
                libraries.add(Path(entry["path"]).resolve())

    return sorted(libraries)


def find_games():
    games = {}

    for library in find_libraries():
        steamapps = library / "steamapps"

        for manifest in steamapps.glob("appmanifest_*.acf"):
            try:
                with manifest.open(encoding="utf-8") as file:
                    data = vdf.load(file)["AppState"]

                appid = data["appid"]

                games[appid] = {
                    "appid": appid,
                    "name": data["name"],
                    "library": library,
                }

            except (OSError, ValueError, KeyError):
                continue

    return games
