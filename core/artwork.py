
from PySide6.QtGui import QImageReader

from core.steam import find_steam_root


IMAGE_EXTENSIONS = [
    ".png",
    ".jpg",
    ".jpeg",
    ".webp",
    ".ico",
]


ARTWORK_PRIORITY = {
    "header": [
        ("custom", ""),
        ("cache", "library_header.jpg"),
        ("cache", "header.jpg"),
        ("custom", "_hero"),
        ("cache", "library_hero.jpg"),
        ("cache", "library_capsule.jpg"),
    ],
    "hero": [
        ("custom", "_hero"),
        ("cache", "library_hero.jpg"),
        ("custom", ""),
        ("cache", "library_header.jpg"),
        ("cache", "header.jpg"),
    ],
    "capsule": [
        ("custom", "p"),
        ("cache", "library_600x900.jpg"),
        ("cache", "library_capsule.jpg"),
    ],
    "logo": [
        ("custom", "_logo"),
        ("cache", "logo.png"),
    ],
    "icon": [
        ("custom", "_icon"),
    ],
}


def valid_artwork(path, artwork_type):
    """Validate image dimensions and orientation."""

    if not path.is_file():
        return False

    reader = QImageReader(str(path))
    size = reader.size()

    if not size.isValid() or size.height() <= 0:
        return False

    ratio = size.width() / size.height()

    if artwork_type in ("header", "hero"):
        return ratio >= 1.5

    if artwork_type == "capsule":
        return ratio < 1.0

    return True


def find_artwork(appid, artwork_type="header", profile=None):
    """Find artwork with the correct orientation."""

    appid = str(appid)
    root = find_steam_root()

    userdata = root / "userdata"
    cache = root / "appcache/librarycache"
    app_cache = cache / appid

    if profile:
        grids = [
            userdata / str(profile) / "config/grid"
        ]
    else:
        grids = sorted(
            userdata.glob("*/config/grid")
        )

    priorities = ARTWORK_PRIORITY.get(
        artwork_type, []
    )

    for source, filename in priorities:

        if source == "custom":
            for grid in grids:
                for extension in IMAGE_EXTENSIONS:
                    path = grid / f"{appid}{filename}{extension}"

                    if valid_artwork(path, artwork_type):
                        return path

        elif source == "cache":
            if app_cache.is_dir():
                for path in sorted(app_cache.rglob(filename)):
                    if valid_artwork(path, artwork_type):
                        return path

            legacy = cache / f"{appid}_{filename}"

            if valid_artwork(legacy, artwork_type):
                return legacy

    return None
