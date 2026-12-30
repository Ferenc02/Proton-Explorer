
from core.steam import find_libraries, find_games


def find_prefixes():
    games = find_games()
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

            prefixes.append({
                "appid": appid,
                "name": game["name"] if game else f"Unknown ({appid})",
                "compatdata": folder,
                "prefix": pfx,
                "drive_c": pfx / "drive_c",
                "library": library,
                "installed": game is not None,
            })

    return sorted(prefixes, key=lambda x: x["name"].lower())
