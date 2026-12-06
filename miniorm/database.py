import os
import sqlite3


class Database:
    """SQLite connection manager used by the custom MiniORM."""

    def __init__(self, database_name=None, query_logging=True):
        self.database_name = database_name or os.getenv("MINIORM_DB_PATH", "miniorm.db")
        self.connection = None
        self.query_logging = query_logging

    def log_query(self, query):
        print("[SQL QUERY]", query)

    def connect(self):
        if self.connection is None:
            self.connection = sqlite3.connect(self.database_name)
            self.connection.execute("PRAGMA foreign_keys = ON")
            if self.query_logging:
                self.connection.set_trace_callback(self.log_query)
        return self.connection

    def close(self):
        if self.connection is not None:
            self.connection.close()
            self.connection = None

    def __enter__(self):
        return self.connect()

    def __exit__(self, exc_type, exc_value, traceback):
        if self.connection is not None:
            if exc_type is not None:
                self.connection.rollback()
                print("Transaction rolled back!")
            else:
                self.connection.commit()
                print("Transaction committed!")
            self.close()
