"""Interfaces the use cases need. Infrastructure implements them."""

from dataclasses import dataclass
from types import TracebackType
from typing import Protocol, Self

from photo_manager.domain.sources import PhotoSource, SourceId, VolumeIdentity


class PhotoSourceRepository(Protocol):
    def add(self, source: PhotoSource) -> None: ...

    def get(self, source_id: SourceId) -> PhotoSource | None: ...

    def list_all(self) -> list[PhotoSource]: ...

    def save(self, source: PhotoSource) -> None: ...


class UnitOfWork(Protocol):
    """Leaving the block without commit() discards the changes."""

    sources: PhotoSourceRepository

    def __enter__(self) -> Self: ...

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None: ...

    def commit(self) -> None: ...


@dataclass(frozen=True)
class Folder:
    """A readable directory as it is right now."""

    path: str  # absolute, symbolic links resolved
    volume: VolumeIdentity | None  # None: the volume has no UUID
    is_empty: bool


class VolumeProbe(Protocol):
    """Read-only view of folders and mounted volumes."""

    def inspect(self, path: str) -> Folder | None:
        """Return None if the path is not a readable directory."""
        ...

    def resolve(self, path: str) -> str:
        """Absolute path with links resolved; the path need not exist."""
        ...

    def locate(self, volume: VolumeIdentity) -> str | None:
        """Where that folder is mounted now, or None if it cannot be found."""
        ...
