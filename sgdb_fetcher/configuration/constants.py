from pathlib import Path

# LOCATIONS
USER_HOME: Path = Path.home()
CONFIG_LOCATION: str = f"{USER_HOME}/.config/sgdb_fetcher/settings.cfg"
IMAGE_LOCATION: str = "resources/images"
# DB
DB_LOCATION: str = f"{USER_HOME}/.config/sgdb_fetcher/games.db"
DB_CREATE_QUERY: str = """
        CREATE TABLE IF NOT EXISTS games(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            slug TEXT NOT NULL UNIQUE,
            launcher TEXT NOT NULL,
            sgdb_id INTEGER
        );"""
DB_LUTRIS_SELECT_ALL_GAMES: str = "SELECT name,slug FROM games;"
DB_SELECT_ALL_GAMES: str = "SELECT id,name,slug,launcher FROM games;"
DB_SELECT_GAME_FROM_ID: str = (
    "SELECT id,name,slug,launcher,sgdb_id FROM games WHERE id=?;"
)
DB_UPDATE_GAME: str = "UPDATE games SET {key} = ? WHERE id = ?"
DB_INSERT_GAMES: str = """
INSERT INTO games (name,slug,launcher)
VALUES (?,?,?) ON CONFLICT(slug) DO NOTHING"""


# IMAGES
class IMAGE_TYPE:
    COVERTART: int = 0
    BANNER: int = 1
    ICON: int = 2


IMAGE_URL: list[str] = [
    "https://www.steamgriddb.com/api/v2/grids/game/{id}",
    "https://www.steamgriddb.com/api/v2/heroes/game/{id}",
    "https://www.steamgriddb.com/api/v2/icons/game/{id}",
]

# CONFIG
CONFIG_DEFAULT_VALUE: dict[str, dict[str, str]] = {
    "API": {
        "token": "",
    },
    "DB": {
        "lutris": f"{USER_HOME}/.local/share/lutris/pga.db",
    },
    "IMG": {
        "coverart": f"{USER_HOME}/.local/share/lutris/coverart/",
        "banner": f"{USER_HOME}/.local/share/lutris/banners/",
        "icon": f"{USER_HOME}/.local/share/icons/hicolor/128x128/apps/",
    },
}
CONFIG_TYPE: dict[str, dict[str, list[str]]] = {
    "API": {
        "token": ["str"],
    },
    "DB": {
        "lutris": ["file", "*.db", "DB file"],
    },
    "IMG": {
        "coverart": ["dir"],
        "banner": ["dir"],
        "icon": ["dir"],
    },
}

# ERROR MESSAGES
SGDB_TOKEN_ERROR_MSG: str = "SGDB Token not found."
SGDB_ID_ERROR_MSG: str = "ID not found"
LUTRIS_DB_NOT_FOUND_MSG: str = "pga.db not found."
# API
API_HEADER: dict[str, str] = {"Authorization": "Bearer {token}"}
