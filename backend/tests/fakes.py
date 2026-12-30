"""In-memory stand-ins for the application ports."""

from copy import deepcopy

from photo_manager.application.ports import Folder
from photo_manager.domain.sources import PhotoSource, SourceId, VolumeIdentity


class FakeSources:
    def __init__(self, items: dict[SourceId, PhotoSource]) -> None:
        self.items = items

    def add(self, source: PhotoSource) -> None:
        self.items[source.id] = deepcopy(source)

    def get(self, source_id: SourceId) -> PhotoSource | None:
        return deepcopy(self.items.get(source_id))

    def list_all(self) -> list[PhotoSource]:
        return deepcopy(list(self.items.values()))

    def save(self, source: PhotoSource) -> None:
        self.items[source.id] = deepcopy(source)


class FakeStore:
    """Call it to get a unit of work; only committed changes are kept."""

    def __init__(self) -> None:
        self.committed: dict[SourceId, PhotoSource] = {}

    def __call__(self) -> "FakeUnitOfWork":
        return FakeUnitOfWork(self)


class FakeUnitOfWork:
    def __init__(self, store: FakeStore) -> None:
        self._store = store

    def __enter__(self) -> "FakeUnitOfWork":
        self.sources = FakeSources(deepcopy(self._store.committed))
        return self

    def __exit__(self, *args: object) -> None:
        return None

    def commit(self) -> None:
        self._store.committed = deepcopy(self.sources.items)


class FakeProbe:
    def __init__(self) -> None:
        self.folders: dict[str, Folder] = {}

    def put(
        self,
        path: str,
        uuid: str | None = "A",
        inside: str = "photos",
        is_empty: bool = False,
    ) -> None:
        volume = None if uuid is None else VolumeIdentity(uuid, inside)
        self.folders[path] = Folder(path, volume, is_empty)

    def remove(self, path: str) -> None:
        del self.folders[path]

    def inspect(self, path: str) -> Folder | None:
        return self.folders.get(path)

    def resolve(self, path: str) -> str:
        return path

    def locate(self, volume: VolumeIdentity) -> str | None:
        return next(
            (f.path for f in self.folders.values() if f.volume == volume), None
        )
