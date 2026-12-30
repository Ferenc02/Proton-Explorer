
import vdf

from core.steam import find_steam_root
from pathlib import Path

def find_compat_mapping(data):
    """Recursively locate Steam's compatibility mapping."""

    if not isinstance(data, dict):
        return {}

    for key, value in data.items():
        if key.lower() == "compattoolmapping":
            if isinstance(value, dict):
                return value

        if isinstance(value, dict):
            result = find_compat_mapping(value)

            if result:
                return result

    return {}


def load_compat_mapping():
    """Read compatibility tool settings from Steam."""

    config = find_steam_root() / "config/config.vdf"

    if not config.is_file():
        return {}

    try:
        with config.open(encoding="utf-8") as file:
            data = vdf.load(file)

        return find_compat_mapping(data)

    except (OSError, ValueError):
        return {}


def format_tool_name(name):
    """Convert known internal names into readable names."""

    names = {
        "proton_experimental": "Proton Experimental",
        "proton_hotfix": "Proton Hotfix",
        "proton-cachyos-slr": "Proton CachyOS (SLR)",
        "proton-cachyos": "Proton CachyOS",
    }

    return names.get(name, name)


def get_configured_proton(appid):
    """Return the configured compatibility tool."""

    mapping = load_compat_mapping()
    appid = str(appid)

    game = mapping.get(appid, {})
    name = game.get("name", "")

    if name:
        return format_tool_name(name), "Per-game override"

    default = mapping.get("0", {})
    name = default.get("name", "")

    if name:
        return format_tool_name(name), "Global default"

    return "Automatic / Unknown", "Steam managed"


def get_prefix_version(compatdata):
    """Read the recorded prefix compatibility version."""

    version_file = compatdata / "version"

    try:
        version = version_file.read_text().strip()
        return version or "Unknown"

    except OSError:
        return "Unknown"


def get_recorded_proton(compatdata):
    """Identify the tool recorded in Proton config_info."""

    config_file = compatdata / "config_info"

    try:
        lines = config_file.read_text().splitlines()
    except (OSError, UnicodeError):
        return "Unknown"

    for line in lines:
        if not line.startswith("/"):
            continue

        path = Path(line.strip())
        parts = path.parts

        for directory in ("compatibilitytools.d", "common"):
            if directory in parts:
                index = parts.index(directory)

                if index + 1 < len(parts):
                    return format_tool_name(parts[index + 1])

    return "Unknown"


def get_proton_info(prefix):
    """Collect compatibility information for a prefix."""

    tool, source = get_configured_proton(
        prefix["appid"]
    )

    return {
        "tool": tool,
        "source": source,
        "recorded_tool": get_recorded_proton(
            prefix["compatdata"]
        ),
        "prefix_version": get_prefix_version(
            prefix["compatdata"]
        ),
    }
