
from core.steam import find_steam_root


ARTWORK_FILENAMES = {
    "header": [
        "library_header.jpg",
        "header.jpg",
        "library_hero.jpg",
        "library_capsule.jpg",
        "library_600x900.jpg",
    ],
    "hero": [
        "library_hero.jpg",
        "library_header.jpg",
        "header.jpg",
    ],
    "capsule": [
        "library_capsule.jpg",
        "library_600x900.jpg",
    ],
    "logo": [
        "logo.png",
    ],
}


def find_artwork(appid, artwork_type="header"):
    appid = str(appid)

    cache = find_steam_root() / "appcache/librarycache"
    app_cache = cache / appid

    filenames = ARTWORK_FILENAMES.get(artwork_type, [])

    for filename in filenames:
        if app_cache.is_dir():
            matches = sorted(app_cache.rglob(filename))

            if matches:
                return matches[0]

        # Support older Steam cache layouts
        legacy = cache / f"{appid}_{filename}"

        if legacy.is_file():
            return legacy

    return None
