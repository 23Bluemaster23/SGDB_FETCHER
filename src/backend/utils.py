import os
from pathlib import Path


def get_real_path(rel_path: str):
    cwd: Path = Path.cwd()
    appdir:str | None = os.getenv('APP_DIR')
    if appdir:
        path:Path = Path(appdir) / 'usr/share/SGDB_FETCHER' / rel_path
        return path

    # DEV MODE
    path:Path = cwd / 'src' / rel_path
    return path
