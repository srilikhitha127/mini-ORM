
import sqlite3


class MigrationManager:

    def __init__(self, database_name="miniorm.db"):
        self.database_name = database_name

    def connect(self):
        return sqlite3.connect(self.database_name)

    def create_migrations_table(self):

        connection = self.connect()

        try:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS miniorm_migrations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    migration_name TEXT UNIQUE NOT NULL,
                    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            connection.commit()
            print("Migrations table ready!")

        finally:
            connection.close()

    def apply(self, migration_name, sql_statements):

        connection = self.connect()

        try:
            self.create_migrations_table()

            result = connection.execute(
                "SELECT migration_name FROM miniorm_migrations WHERE migration_name = ?",
                (migration_name,)
            ).fetchone()

            if result:
                print(f"Migration '{migration_name}' already applied!")
                return

            for sql in sql_statements:
                connection.execute(sql)

            connection.execute(
                "INSERT INTO miniorm_migrations (migration_name) VALUES (?)",
                (migration_name,)
            )

            connection.commit()
            print(f"Migration '{migration_name}' applied successfully!")

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    def applied_migrations(self):

        connection = self.connect()

        try:
            self.create_migrations_table()

            rows = connection.execute(
                "SELECT migration_name FROM miniorm_migrations"
            ).fetchall()

            return [row[0] for row in rows]

        finally:
            connection.close()
