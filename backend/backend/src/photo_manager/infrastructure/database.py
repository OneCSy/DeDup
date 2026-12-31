"""Opens the SQLite database and brings it up to date."""

from pathlib import Path
from typing import Any

from alembic import command
from alembic.config import Config
from sqlalchemy import Connection, Engine, create_engine, event
from sqlalchemy.engine import URL

MIGRATIONS = Path(__file__).parent / "migrations"


def open_database(file: Path) -> Engine:
    """Create the folder and file if needed, then run migrations."""
    file.parent.mkdir(parents=True, exist_ok=True)
    engine = create_engine(URL.create("sqlite", database=str(file)))
    event.listen(engine, "connect", _configure)
    event.listen(engine, "begin", _begin)

    config = Config()
    # Config treats % as interpolation.
    config.set_main_option("script_location", str(MIGRATIONS).replace("%", "%%"))
    with engine.begin() as connection:
        config.attributes["connection"] = connection
        command.upgrade(config, "head")
    return engine


def _configure(dbapi_connection: Any, record: Any) -> None:
    # Stop the sqlite3 module opening transactions; _begin does it.
    dbapi_connection.isolation_level = None
    dbapi_connection.execute("PRAGMA foreign_keys=ON")


def _begin(connection: Connection) -> None:
    # Take the write lock first, so "read, check, insert" cannot race.
    connection.exec_driver_sql("BEGIN IMMEDIATE")
