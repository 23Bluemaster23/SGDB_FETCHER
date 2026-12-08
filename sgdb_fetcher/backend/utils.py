import os
from pathlib import Path


def get_real_path(*rel_path: str) -> Path:
    root_path: Path = Path(__file__).resolve().parent.parent

    return root_path.joinpath(*rel_path)
