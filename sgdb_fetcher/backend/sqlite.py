from typing import Any

import os
import sqlite3
from pathlib import Path

from ..backend import configparser
from ..configuration.constants import DB_LOCATION


def import_from_lutris() -> sqlite3.OperationalError | None:
    try:
        con:sqlite3.Connection = sqlite3.connect(configparser.get_config("DB", "lutris"))
        cur:sqlite3.Cursor = con.cursor()
        _ = cur.execute("SELECT name,slug FROM games;")
        lutris_data:list[tuple[*tuple[Any, ...], str]] = cur.fetchall()
        cur.close()
        con.close()

        new_data: list[tuple[*tuple[Any, ...], str]] = [game + ("lutris",) for game in lutris_data]

        con = sqlite3.connect(Path(DB_LOCATION))
        cur = con.cursor()
        _ = cur.executemany(
            """
            INSERT INTO games (name,slug,launcher)
            VALUES (?,?,?) ON CONFLICT(slug) DO NOTHING""",
            new_data,
        )
        con.commit()
        con.close()
    except sqlite3.OperationalError as e:
        return e


def delete_database():
    if os.path.exists(configparser.get_path(DB_LOCATION)):
        try:
            os.remove(configparser.get_path(DB_LOCATION))
        except PermissionError as e:
            print(e)


def create_database():
    con:sqlite3.Connection = sqlite3.connect(Path(DB_LOCATION))
    cur:sqlite3.Cursor = con.cursor()

    _ = cur.execute("""
            CREATE TABLE IF NOT EXISTS games(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                slug TEXT NOT NULL UNIQUE,
                launcher TEXT NOT NULL,
                sgdb_id INTEGER
            );""")
    con.commit()


def check_db_exist():
    if not Path(DB_LOCATION).is_file():
        delete_database()
        create_database()
        _ = import_from_lutris()


def get_games() -> list[dict[str, str]]:
    con:sqlite3.Connection = sqlite3.connect(Path(DB_LOCATION))
    con.row_factory = sqlite3.Row
    cur:sqlite3.Cursor = con.cursor()

    _ = cur.execute("SELECT id,name,slug,launcher FROM games;")
    return cur.fetchall()


def update_game_database():
    check_db_exist()
    error = import_from_lutris()
    return error


def get_game(id: int) -> dict[str,str]:
    con:sqlite3.Connection = sqlite3.connect(Path(DB_LOCATION))
    con.row_factory = sqlite3.Row
    cur:sqlite3.Cursor = con.cursor()

    _ = cur.execute("SELECT id,name,slug,launcher,sgdb_id FROM games WHERE id=?;", [id])
    return cur.fetchone()


def set_game_data(id: int, key: str, value: str):
    con: sqlite3.Connection = sqlite3.connect(Path(DB_LOCATION))
    cur: sqlite3.Cursor = con.cursor()
    _ = cur.execute(f"UPDATE games SET {key} = ? WHERE id = ?", (value, id))
    con.commit()
    con.close()
