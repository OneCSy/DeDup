"""SQLite repositories and the unit of work."""

from datetime import UTC, datetime
from types import TracebackType
from typing import Any, Self

from sqlalchemy import Connection, Engine, Row, insert, select, update

from photo_manager.domain.sources import (
    Availability,
    PhotoSource,
    SourceId,
    SourceType,
    VolumeIdentity,
)
from photo_manager.infrastructure.schema import photo_sources


class SqlitePhotoSourceRepository:
    def __init__(self, connection: Connection) -> None:
        self._connection = connection

    def add(self, source: PhotoSource) -> None:
        self._connection.execute(insert(photo_sources).values(_values(source)))

    def get(self, source_id: SourceId) -> PhotoSource | None:
        query = select(photo_sources).where(photo_sources.c.id == source_id)
        row = self._connection.execute(query).one_or_none()
        return None if row is None else _source(row)

    def list_all(self) -> list[PhotoSource]:
        query = select(photo_sources).order_by(
            photo_sources.c.created_at, photo_sources.c.id
        )
        return [_source(row) for row in self._connection.execute(query)]

    def save(self, source: PhotoSource) -> None:
        self._connection.execute(
            update(photo_sources)
            .where(photo_sources.c.id == source.id)
            .values(_values(source))
        )


class SqliteUnitOfWork:
    """Leaving the block without commit() discards the changes."""

    sources: SqlitePhotoSourceRepository

    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    def __enter__(self) -> Self:
        self._connection = self._engine.connect()
        self.sources = SqlitePhotoSourceRepository(self._connection)
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self._connection.close()  # rolls back anything uncommitted

    def commit(self) -> None:
        self._connection.commit()


def _values(source: PhotoSource) -> dict[str, Any]:
    volume = source.volume
    return {
        "id": source.id,
        "name": source.name,
        "source_type": source.source_type.value,
        "root_path": source.root_path,
        "volume_uuid": None if volume is None else volume.volume_uuid,
        "path_in_volume": None if volume is None else volume.path_in_volume,
        "availability": source.availability.value,
        "last_seen_at": _text(source.last_seen_at),
        "created_at": _text(source.created_at),
    }


def _source(row: Row[Any]) -> PhotoSource:
    volume = None
    if row.volume_uuid is not None:
        volume = VolumeIdentity(row.volume_uuid, row.path_in_volume)
    return PhotoSource(
        id=SourceId(row.id),
        name=row.name,
        source_type=SourceType(row.source_type),
        root_path=row.root_path,
        volume=volume,
        availability=Availability(row.availability),
        created_at=datetime.fromisoformat(row.created_at),
        last_seen_at=(
            None
            if row.last_seen_at is None
            else datetime.fromisoformat(row.last_seen_at)
        ),
    )


def _text(moment: datetime | None) -> str | None:
    return None if moment is None else moment.astimezone(UTC).isoformat()
