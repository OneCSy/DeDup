"""Use cases: register, list and check photo sources."""

from collections.abc import Callable, Sequence
from datetime import UTC, datetime
from pathlib import PurePath
from uuid import uuid4

from photo_manager.application.errors import (
    ConfirmationRequired,
    InvalidSourceName,
    InvalidSourcePath,
    SourceNotFound,
    SourceOverlap,
)
from photo_manager.application.ports import Folder, UnitOfWork, VolumeProbe
from photo_manager.domain.sources import (
    Availability,
    PhotoSource,
    SourceId,
    SourceType,
    paths_overlap,
)

UnitOfWorkFactory = Callable[[], UnitOfWork]
Clock = Callable[[], datetime]


def utc_now() -> datetime:
    return datetime.now(UTC)


class RegisterSource:
    def __init__(
        self,
        uow_factory: UnitOfWorkFactory,
        probe: VolumeProbe,
        protected_folders: Sequence[str],  # database and preview folders
        clock: Clock = utc_now,
    ) -> None:
        self._uow_factory = uow_factory
        self._probe = probe
        self._protected_folders = tuple(protected_folders)
        self._clock = clock

    def __call__(
        self,
        name: str,
        source_type: SourceType,
        root_path: str,
        confirm_path_only: bool = False,
    ) -> PhotoSource:
        name = name.strip()
        if not name:
            raise InvalidSourceName("Enter a name for the source.")
        folder = self._readable_folder(root_path)
        self._reject_protected(folder)

        with self._uow_factory() as uow:
            self._reject_overlap(folder, uow.sources.list_all())
            if folder.volume is None and not confirm_path_only:
                raise ConfirmationRequired(
                    "This volume has no UUID, so it can only be identified by "
                    "its path. Confirm to register it anyway."
                )
            now = self._clock()
            source = PhotoSource(
                id=SourceId(str(uuid4())),
                name=name,
                source_type=source_type,
                root_path=folder.path,
                volume=folder.volume,
                availability=Availability.AVAILABLE,
                created_at=now,
                last_seen_at=now,
            )
            uow.sources.add(source)
            uow.commit()
        return source

    def _readable_folder(self, root_path: str) -> Folder:
        if not PurePath(root_path).is_absolute():
            raise InvalidSourcePath("Enter a full path, not a relative one.")
        folder = self._probe.inspect(root_path)
        if folder is None:
            raise InvalidSourcePath("The path is not a readable folder.")
        return folder

    def _reject_protected(self, folder: Folder) -> None:
        for protected in self._protected_folders:
            if paths_overlap(folder.path, self._probe.resolve(protected)):
                raise SourceOverlap(
                    "The folder overlaps one the app writes to: " + protected
                )

    def _reject_overlap(
        self, folder: Folder, existing: list[PhotoSource]
    ) -> None:
        for other in existing:
            # The volume check also catches a drive mounted somewhere new.
            same_files = (
                folder.volume is not None
                and other.volume is not None
                and folder.volume.overlaps(other.volume)
            )
            if same_files or paths_overlap(folder.path, other.root_path):
                raise SourceOverlap(
                    f"The folder overlaps the source '{other.name}'."
                )


class ListSources:
    def __init__(self, uow_factory: UnitOfWorkFactory) -> None:
        self._uow_factory = uow_factory

    def __call__(self) -> list[PhotoSource]:
        with self._uow_factory() as uow:
            return uow.sources.list_all()


class CheckSourceAvailability:
    def __init__(
        self,
        uow_factory: UnitOfWorkFactory,
        probe: VolumeProbe,
        clock: Clock = utc_now,
    ) -> None:
        self._uow_factory = uow_factory
        self._probe = probe
        self._clock = clock

    def __call__(self, source_id: SourceId) -> PhotoSource:
        with self._uow_factory() as uow:
            source = uow.sources.get(source_id)
            if source is None:
                raise SourceNotFound("No source has this id.")
            self._update(source)
            uow.sources.save(source)
            uow.commit()
        return source

    def _update(self, source: PhotoSource) -> None:
        folder = self._probe.inspect(source.root_path)
        if source.volume is None:
            if folder is None:
                source.mark_unavailable()
            else:
                source.mark_available(folder.path, self._clock())
            return

        if folder is not None and folder.volume == source.volume:
            source.mark_available(folder.path, self._clock())
            return

        moved = self._find_moved(source)
        if moved is not None:
            source.mark_available(moved.path, self._clock())
        elif folder is None or folder.is_empty:
            # An empty folder is usually a mount point left behind.
            source.mark_unavailable()
        else:
            source.mark_identity_mismatch()

    def _find_moved(self, source: PhotoSource) -> Folder | None:
        assert source.volume is not None
        path = self._probe.locate(source.volume)
        if path is None:
            return None
        folder = self._probe.inspect(path)
        if folder is None or folder.volume != source.volume:
            return None
        return folder
