from pathlib import Path

import pytest

from photo_manager.domain.sources import VolumeIdentity
from photo_manager.infrastructure.volumes import LinuxVolumeProbe


class Machine:
    """Temporary folders with a made-up mount table."""

    def __init__(self, base: Path) -> None:
        self.base = base
        self.mountinfo = base / "mountinfo"
        self.uuids = base / "by-uuid"
        self.uuids.mkdir()
        self.lines: list[str] = []
        self.mount("system", base, uuid="SYSTEM")

    def mount(
        self, device: str, point: Path, uuid: str | None, root: str = "/"
    ) -> None:
        node = self.base / f"dev-{device}"
        node.touch()
        if uuid is not None and not (self.uuids / uuid).is_symlink():
            (self.uuids / uuid).symlink_to(node)
        point.mkdir(parents=True, exist_ok=True)
        escaped = str(point).replace(" ", "\\040")
        self.lines.append(
            f"1 1 8:1 {root} {escaped} rw shared:1 - ext4 {node} rw"
        )
        self._write()

    def unmount(self) -> None:
        self.lines.pop()
        self._write()

    def _write(self) -> None:
        self.mountinfo.write_text("\n".join(self.lines) + "\n")

    def probe(self) -> LinuxVolumeProbe:
        return LinuxVolumeProbe(self.mountinfo, self.uuids)


@pytest.fixture
def machine(tmp_path: Path) -> Machine:
    return Machine(tmp_path.resolve())


def test_identifies_folder_on_a_drive(machine) -> None:
    point = machine.base / "My Drive"
    machine.mount("usb", point, "0016-41DC")
    (point / "trip").mkdir()
    probe = machine.probe()
    assert probe.inspect(str(point)).volume == VolumeIdentity("0016-41DC", ".")
    folder = probe.inspect(str(point / "trip"))
    assert folder.volume == VolumeIdentity("0016-41DC", "trip")
    assert folder.is_empty


def test_bind_mount_keeps_the_path_in_the_volume(machine) -> None:
    point = machine.base / "bound"
    machine.mount("usb", point, "A", root="/photos")
    volume = VolumeIdentity("A", "photos")
    assert machine.probe().inspect(str(point)).volume == volume
    assert machine.probe().locate(volume) == str(point)


def test_later_mount_on_the_same_point_wins(machine) -> None:
    point = machine.base / "drive"
    machine.mount("one", point, "A")
    machine.mount("two", point, "B")
    assert machine.probe().inspect(str(point)).volume.volume_uuid == "B"
    assert machine.probe().locate(VolumeIdentity("A", ".")) is None


def test_finds_a_volume_at_a_new_mount(machine) -> None:
    machine.mount("usb", machine.base / "old", "A")
    machine.unmount()
    volume = VolumeIdentity("A", ".")
    assert machine.probe().locate(volume) is None
    machine.mount("usb", machine.base / "new", "A")
    assert machine.probe().locate(volume) == str(machine.base / "new")


def test_volume_without_uuid(machine) -> None:
    point = machine.base / "share"
    machine.mount("net", point, uuid=None)
    assert machine.probe().inspect(str(point)).volume is None


def test_missing_folder_and_file_are_not_folders(machine) -> None:
    probe = machine.probe()
    assert probe.inspect(str(machine.base / "nope")) is None
    assert probe.inspect(str(machine.mountinfo)) is None
