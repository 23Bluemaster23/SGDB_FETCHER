import os
from pathlib import Path


def get_real_path(rel_path: str):
    path: Path = Path()
    # DEV MODE
    path = Path(__file__).resolve().parent
    for base in (path, *path.parents):
        res = base / rel_path
        print(res)
        if res.is_file() or res.is_dir():
            return res
