
from miniorm.database import Database


def test_database_connection():

    db = Database(":memory:")

    connection = db.connect()

    assert connection is not None

    result = connection.execute("SELECT 1").fetchone()

    assert result == (1,)

    db.close()


def test_database_close():

    db = Database(":memory:")

    db.connect()
    db.close()

    assert db.connection is None
