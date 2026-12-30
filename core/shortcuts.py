
import vdf

from core.steam import find_steam_root


def find_shortcuts():
    """Find non-Steam shortcuts across Steam profiles."""

    userdata = find_steam_root() / "userdata"
    shortcuts = {}

    for path in sorted(userdata.glob("*/config/shortcuts.vdf")):
        try:
            with path.open("rb") as file:
                data = vdf.binary_load(file)

        except (OSError, ValueError):
            continue

        profile = path.parent.parent.name

        for shortcut in data.get("shortcuts", {}).values():
            shortcut = {
                key.lower(): value
                for key, value in shortcut.items()
            }

            try:
                appid = str(
                    int(shortcut["appid"]) & 0xFFFFFFFF
                )
            except (KeyError, ValueError, TypeError):
                continue

            shortcuts.setdefault(appid, {
                "appid": appid,
                "name": shortcut.get("appname", "Unknown"),
                "exe": shortcut.get("exe", ""),
                "start_dir": shortcut.get("startdir", ""),
                "launch_options": shortcut.get("launchoptions", ""),
                "profile": profile,
                "type": "non-steam",
            })

    return shortcuts
