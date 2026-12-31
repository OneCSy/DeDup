import os
from datetime import UTC, datetime
from pathlib import Path

import pytest
from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from photo_manager.application.sources import (
    CheckSourceAvailability,
    ListSources,
    RegisterSource,
)
from photo_manager.domain.sources import (
    Availability,
    PhotoSource,
    SourceId,
    SourceType,
    VolumeIdentity,
)
from photo_manager.infrastructure.database import open_database
from photo_manager.infrastructure.repositories import SqliteUnitOfWork
from photo_manager.infrastructure.schema import metadata
from photo_manager.infrastructure.volumes import LinuxVolumeProbe

NOW = datetime(2026, 12, 30, 10, 30, tzinfo=UTC)


def make_source(volume: VolumeIdentity | None) -> PhotoSource:
    return PhotoSource(
        SourceId("1"), "Trip", SourceType.EXTERNAL_DRIVE, "/mnt/a", volume,
        Availability.AVAILABLE, NOW, NOW,
    )


def factory(file: Path):
    engine = open_database(file)
    return lambda: SqliteUnitOfWork(engine)


@pytest.mark.parametrize("volume", [VolumeIdentity("A", "photos"), None])
def test_source_survives_reopening(tmp_path, volume) -> None:
    file = tmp_path / "database" / "test.db"
    source = make_source(volume)
    with factory(file)() as uow:
        uow.sources.add(source)
        uow.commit()
    with factory(file)() as uow:
        assert uow.sources.get(source.id) == source
        assert uow.sources.list_all() == [source]


def test_save_updates_and_uncommitted_is_discarded(tmp_path) -> None:
    uows = factory(tmp_path / "test.db")
    source = make_source(None)
    with uows() as uow:
        uow.sources.add(source)
    with uows() as uow:
        assert uow.sources.list_all() == []
        uow.sources.add(source)
        uow.commit()
    source.mark_unavailable()
    with uows() as uow:
        uow.sources.save(source)
        uow.commit()
    with uows() as uow:
        assert uow.sources.get(source.id) == source


@pytest.mark.parametrize("column", ["source_type", "availability"])
def test_unknown_values_are_refused(tmp_path, column) -> None:
    engine = open_database(tmp_path / "test.db")
    with SqliteUnitOfWork(engine) as uow:
        uow.sources.add(make_source(None))
        uow.commit()
    with pytest.raises(IntegrityError), engine.begin() as connection:
        connection.execute(text(f"UPDATE photo_sources SET {column} = 'x'"))


def test_migration_matches_schema(tmp_path) -> None:
    engine = open_database(tmp_path / "test.db")
    with engine.connect() as connection:
        context = MigrationContext.configure(connection)
        assert compare_metadata(context, metadata) == []


def test_register_and_check_leave_the_source_unchanged(tmp_path) -> None:
    root = tmp_path / "photos"
    root.mkdir()
    photo = root / "a.jpg"
    photo.write_bytes(b"data")
    os.utime(photo, ns=(1_000, 1_000))
    before = (root.stat().st_mtime_ns, photo.stat().st_mtime_ns)

    uows = factory(tmp_path / "database" / "test.db")
    probe = LinuxVolumeProbe()
    source = RegisterSource(uows, probe, [str(tmp_path / "database")])(
        "x", SourceType.EXTERNAL_DRIVE, str(root), confirm_path_only=True
    )
    CheckSourceAvailability(uows, probe)(source.id)

    assert [s.id for s in ListSources(uows)()] == [source.id]
    assert os.listdir(root) == ["a.jpg"]
    assert photo.read_bytes() == b"data"
    assert (root.stat().st_mtime_ns, photo.stat().st_mtime_ns) == before
