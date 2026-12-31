"""Identifies folders by volume UUID on Linux. Reads only."""

import os
import re
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

from photo_manager.application.ports import Folder
from photo_manager.domain.sources import VolumeIdentity


@dataclass(frozen=True)
class _Mount:
    root: PurePosixPath  # folder of the filesystem that is mounted
    point: PurePosixPath  # where it is mounted
    device: str


class LinuxVolumeProbe:
    def __init__(
        self,
        mountinfo: Path = Path("/proc/self/mountinfo"),
        uuid_folder: Path = Path("/dev/disk/by-uuid"),
    ) -> None:
        self._mountinfo = mountinfo
        self._uuid_folder = uuid_folder

    def inspect(self, path: str) -> Folder | None:
        try:
            real = os.path.realpath(path, strict=True)
            real.encode()  # names that are not UTF-8 cannot be stored
            with os.scandir(real) as entries:
                is_empty = next(entries, None) is None
        except (OSError, ValueError):
            return None
        return Folder(real, self._identify(PurePosixPath(real)), is_empty)

    def resolve(self, path: str) -> str:
        return os.path.realpath(path)

    def locate(self, volume: VolumeIdentity) -> str | None:
        uuids = self._uuids()
        wanted = PurePosixPath("/", volume.path_in_volume)
        for mount in self._mounts():
            if uuids.get(mount.device) != volume.volume_uuid:
                continue
            if not wanted.is_relative_to(mount.root):
                continue
            candidate = mount.point / wanted.relative_to(mount.root)
            # Skips missing folders and ones hidden by a later mount.
            if os.path.isdir(candidate) and self._identify(candidate) == volume:
                return str(candidate)
        return None

    def _identify(self, folder: PurePosixPath) -> VolumeIdentity | None:
        holding = None
        for mount in self._mounts():
            if not folder.is_relative_to(mount.point):
                continue
            # Deepest mount wins; at equal depth, the later one is on top.
            if holding is None or len(mount.point.parts) >= len(
                holding.point.parts
            ):
                holding = mount
        if holding is None:
            return None
        uuid = self._uuids().get(holding.device)
        if uuid is None:
            return None
        inside = holding.root / folder.relative_to(holding.point)
        return VolumeIdentity(uuid, str(inside.relative_to("/")))

    def _mounts(self) -> list[_Mount]:
        text = self._mountinfo.read_text(errors="surrogateescape")
        mounts = []
        for line in text.split("\n"):
            if not line:
                continue
            left, right = line.split(" - ", 1)
            fields = left.split(" ")
            source = _unescape(right.split(" ")[1])
            device = (
                os.path.realpath(source) if source.startswith("/") else source
            )
            mounts.append(
                _Mount(
                    PurePosixPath(_unescape(fields[3])),
                    PurePosixPath(_unescape(fields[4])),
                    device,
                )
            )
        return mounts

    def _uuids(self) -> dict[str, str]:
        """Device path to filesystem UUID."""
        try:
            links = list(self._uuid_folder.iterdir())
        except FileNotFoundError:
            return {}
        return {os.path.realpath(link): link.name for link in links}


def _unescape(field: str) -> str:
    """mountinfo writes space, tab, newline and backslash in octal."""
    return re.sub(r"\\([0-7]{3})", lambda m: chr(int(m[1], 8)), field)
