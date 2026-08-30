# repositories/database.py

import sqlite3


class Database:

    def __init__(self, config):
        self.db_path = config.db_path

    def connect(self):
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def fetch_one(self, query, params=()):
        with self.connect() as connection:
            cursor = connection.execute(query, params)
            row = cursor.fetchone()

            if row is None:
                return None

            return dict(row)

    def fetch_all(self, query, params=()):
        with self.connect() as connection:
            cursor = connection.execute(query, params)
            rows = cursor.fetchall()

            return [dict(row) for row in rows]

    def execute(self, query, params=()):
        with self.connect() as connection:
            cursor = connection.execute(query, params)
            connection.commit()

            return cursor.rowcount