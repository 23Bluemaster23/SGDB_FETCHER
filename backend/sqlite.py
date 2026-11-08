import os
from pathlib import Path
import sqlite3

from backend import configparser
from configuration.constants import DB_LOCATION


def import_from_lutris():

    con = sqlite3.connect(configparser.get_config('DB','lutris'))
    cur = con.cursor()
    cur.execute('SELECT name,slug FROM games;')
    lutris_data = cur.fetchall()
    cur.close()
    con.close()

    new_data = [game + ('lutris',) for game in lutris_data]

    con = create_database()
    cur = con.cursor()
    cur.executemany("""
        INSERT INTO games (name,slug,launcher)
        VALUES (?,?,?)""",new_data)
    con.commit()
    con.close()

def delete_database():
    if os.path.exists(configparser.get_path(DB_LOCATION)):
        try:
            os.remove(configparser.get_path(DB_LOCATION))
        except PermissionError:
            print("No tiene los permisos necesarios para eliminar")
def create_database():
        con = sqlite3.connect(Path(DB_LOCATION).expanduser())
        cur = con.cursor()

        cur.execute("""
            CREATE TABLE IF NOT EXISTS games(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                slug TEXT NOT NULL,
                launcher TEXT NOT NULL,
                sgdb_id INTEGER
            );""")
        con.commit()
        return con

def get_games():
    if  not Path(DB_LOCATION).expanduser().is_file():
        delete_database()
        import_from_lutris()
    con = sqlite3.connect(Path(DB_LOCATION).expanduser())
    con.row_factory = sqlite3.Row
    cur = con.cursor()

    cur.execute('SELECT id,name,slug,launcher FROM games;')
    return cur.fetchall()


def get_game(id:int):
    con = sqlite3.connect(Path(DB_LOCATION).expanduser())
    con.row_factory = sqlite3.Row
    cur = con.cursor()

    cur.execute('SELECT id,name,slug,launcher,sgdb_id FROM games WHERE id=?;',[id])
    return cur.fetchone()

def set_game_data(id:int,key:str,value:str):
    con = sqlite3.connect(Path(DB_LOCATION).expanduser())
    cur = con.cursor()
    cur.execute(f'UPDATE games SET {key} = ? WHERE id = ?',(value,id))
    con.commit()
    con.close()

if __name__ == '__main__':
    import_from_lutris()
