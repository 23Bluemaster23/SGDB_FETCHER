import os
import sqlite3
from pathlib import Path
from typing import Any

from ..backend import configparser
from ..configuration.constants import (
    DB_CREATE_QUERY,
    DB_INSERT_GAMES,
    DB_LOCATION,
    DB_LUTRIS_SELECT_ALL_GAMES,
    DB_SELECT_ALL_GAMES,
    DB_SELECT_GAME_FROM_ID,
    DB_UPDATE_GAME,
)


# Import games from the Lutris database 'pga.db'
def import_from_lutris() -> sqlite3.OperationalError | None:
    try:
        con: sqlite3.Connection = sqlite3.connect(
            configparser.get_config("DB", "lutris")
        )
        cur: sqlite3.Cursor = con.cursor()
        _ = cur.execute(DB_LUTRIS_SELECT_ALL_GAMES)
        lutris_data: list[tuple[*tuple[Any, ...], str]] = cur.fetchall()
        cur.close()
        con.close()

        new_data: list[tuple[*tuple[Any, ...], str]] = [
            game + ("lutris",) for game in lutris_data
        ]

        con = sqlite3.connect(Path(DB_LOCATION))
        cur = con.cursor()
        _ = cur.executemany(
            DB_INSERT_GAMES,
            new_data,
        )
        con.commit()
        con.close()
    except sqlite3.OperationalError as e:
        return e


# Remove the database to create it from scratch
def delete_database():
    if os.path.exists(configparser.get_path(DB_LOCATION)):
        try:
            os.remove(configparser.get_path(DB_LOCATION))
        except PermissionError as e:
            print(e)


# Create default database
def create_database():
    con: sqlite3.Connection = sqlite3.connect(Path(DB_LOCATION))
    cur: sqlite3.Cursor = con.cursor()

    _ = cur.execute(DB_CREATE_QUERY)
    con.commit()


def check_db_exist():
    if not Path(DB_LOCATION).is_file():
        delete_database()
        create_database()
        _ = import_from_lutris()


def get_games() -> list[dict[str, str]]:
    con: sqlite3.Connection = sqlite3.connect(Path(DB_LOCATION))
    con.row_factory = sqlite3.Row
    cur: sqlite3.Cursor = con.cursor()

    _ = cur.execute(DB_SELECT_ALL_GAMES)
    return cur.fetchall()


def update_game_database():
    check_db_exist()
    error = import_from_lutris()
    return error


def get_game(id: int) -> dict[str, str]:
    con: sqlite3.Connection = sqlite3.connect(Path(DB_LOCATION))
    con.row_factory = sqlite3.Row
    cur: sqlite3.Cursor = con.cursor()

    _ = cur.execute(DB_SELECT_GAME_FROM_ID, [id])
    return cur.fetchone()


def set_game_data(id: int, key: str, value: str):
    con: sqlite3.Connection = sqlite3.connect(Path(DB_LOCATION))
    cur: sqlite3.Cursor = con.cursor()
    _ = cur.execute(DB_UPDATE_GAME.format(key=key), (value, id))
    con.commit()
    con.close()
