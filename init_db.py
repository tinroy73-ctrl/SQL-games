import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "lotr_game.db")


def create_database():
    if os.path.exists(DB_PATH):
        print("Database already exists at:", DB_PATH)
        return

    schema_path = os.path.join(BASE_DIR, "db", "schema.sql")
    seeds_path = os.path.join(BASE_DIR, "db", "seeds.sql")

    if not os.path.exists(schema_path) or not os.path.exists(seeds_path):
        raise FileNotFoundError("Database schema or seed files are missing.")

    with sqlite3.connect(DB_PATH) as conn:
        with open(schema_path, "r", encoding="utf-8") as f:
            conn.executescript(f.read())
        with open(seeds_path, "r", encoding="utf-8") as f:
            conn.executescript(f.read())

    print("Created database at:", DB_PATH)


if __name__ == "__main__":
    create_database()
