"""Photo sources: a registered root, its identity and availability."""

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from pathlib import PurePath
from typing import NewType

SourceId = NewType("SourceId", str)


class SourceType(StrEnum):
    EXTERNAL_DRIVE = "external_drive"
    GOOGLE_TAKEOUT = "google_takeout"


class Availability(StrEnum):
    AVAILABLE = "available"
    UNAVAILABLE = "unavailable"
    IDENTITY_MISMATCH = "identity_mismatch"


@dataclass(frozen=True)
class VolumeIdentity:
    """A folder on a volume, independent of where the volume is mounted."""

    volume_uuid: str
    path_in_volume: str  # POSIX style; "." is the volume root

    def overlaps(self, other: "VolumeIdentity") -> bool:
        return self.volume_uuid == other.volume_uuid and paths_overlap(
            self.path_in_volume, other.path_in_volume
        )


def paths_overlap(first: str, second: str) -> bool:
    """True if the folders are the same or one contains the other."""
    a, b = PurePath(first), PurePath(second)
    return a.is_relative_to(b) or b.is_relative_to(a)


@dataclass
class PhotoSource:
    id: SourceId
    name: str
    source_type: SourceType
    root_path: str
    volume: VolumeIdentity | None  # None: identified by path alone
    availability: Availability
    created_at: datetime
    last_seen_at: datetime | None = None

    def mark_available(self, root_path: str, seen_at: datetime) -> None:
        self.root_path = root_path
        self.availability = Availability.AVAILABLE
        self.last_seen_at = seen_at

    def mark_unavailable(self) -> None:
        self.availability = Availability.UNAVAILABLE

    def mark_identity_mismatch(self) -> None:
        self.availability = Availability.IDENTITY_MISMATCH
