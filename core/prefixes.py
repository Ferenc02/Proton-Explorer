
from core.steam import find_libraries, find_games
from core.shortcuts import find_shortcuts


def find_prefixes():
    games = find_games()
    shortcuts = find_shortcuts()
    prefixes = []

    for library in find_libraries():
        compatdata = library / "steamapps/compatdata"

        if not compatdata.is_dir():
            continue

        for folder in compatdata.iterdir():
            if not folder.is_dir() or not folder.name.isdigit():
                continue

            pfx = folder / "pfx"

            if not pfx.is_dir():
                continue

            appid = folder.name

            game = games.get(appid)
            shortcut = shortcuts.get(appid)

            if game:
                name = game["name"]
                game_type = "steam"
                status = "Installed"

            elif shortcut:
                name = shortcut["name"]
                game_type = "non-steam"
                status = "Registered"

            else:
                name = f"Unknown ({appid})"
                game_type = "unknown"
                status = "Unidentified"

            prefixes.append({
                "appid": appid,
                "name": name,
                "type": game_type,
                "status": status,
                "compatdata": folder,
                "prefix": pfx,
                "drive_c": pfx / "drive_c",
                "library": library,
                "installed": game is not None,
                "profile": shortcut["profile"] if shortcut and not game else None,
                "exe": shortcut["exe"] if shortcut and not game else "",
                "start_dir": shortcut["start_dir"] if shortcut and not game else "",
                "launch_options": shortcut["launch_options"] if shortcut and not game else "",
            })

    return sorted(
        prefixes,
        key=lambda x: x["name"].lower()
    )
