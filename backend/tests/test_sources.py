from datetime import UTC, datetime

import pytest

from fakes import FakeProbe, FakeStore
from photo_manager.application.errors import (
    ConfirmationRequired,
    InvalidSourceName,
    InvalidSourcePath,
    SourceNotFound,
    SourceOverlap,
)
from photo_manager.application.sources import (
    CheckSourceAvailability,
    ListSources,
    RegisterSource,
)
from photo_manager.domain.sources import Availability, SourceId, SourceType

NOW = datetime(2026, 12, 30, tzinfo=UTC)
DRIVE = SourceType.EXTERNAL_DRIVE


@pytest.fixture
def store() -> FakeStore:
    return FakeStore()


@pytest.fixture
def probe() -> FakeProbe:
    return FakeProbe()


@pytest.fixture
def register(store: FakeStore, probe: FakeProbe) -> RegisterSource:
    return RegisterSource(
        store, probe, ["/home/u/database", "/home/u/previews"], lambda: NOW
    )


@pytest.fixture
def check(store: FakeStore, probe: FakeProbe) -> CheckSourceAvailability:
    return CheckSourceAvailability(store, probe, lambda: NOW)


def test_register_stores_and_lists_source(store, probe, register) -> None:
    probe.put("/mnt/a/photos")
    source = register("  Trip  ", DRIVE, "/mnt/a/photos")
    assert source.name == "Trip"
    assert source.availability is Availability.AVAILABLE
    assert ListSources(store)() == [source]


def test_blank_name_is_rejected(probe, register) -> None:
    probe.put("/mnt/a")
    with pytest.raises(InvalidSourceName):
        register("  ", DRIVE, "/mnt/a")


@pytest.mark.parametrize("path", ["", "photos", "/mnt/missing"])
def test_bad_path_is_rejected(register, path) -> None:
    with pytest.raises(InvalidSourcePath):
        register("x", DRIVE, path)


@pytest.mark.parametrize(
    "path",
    ["/home/u", "/home/u/database", "/home/u/previews/sub"],
)
def test_app_folders_are_protected(probe, register, path) -> None:
    probe.put(path)
    with pytest.raises(SourceOverlap):
        register("x", DRIVE, path)


@pytest.mark.parametrize("path", ["/mnt/a", "/mnt/a/photos", "/mnt/a/photos/x"])
def test_overlapping_source_is_rejected(probe, register, path) -> None:
    probe.put("/mnt/a/photos")
    register("first", DRIVE, "/mnt/a/photos")
    probe.put(path, uuid="B")
    with pytest.raises(SourceOverlap):
        register("second", DRIVE, path)


def test_sibling_with_shared_prefix_is_allowed(probe, register) -> None:
    probe.put("/mnt/a/photos", inside="photos")
    probe.put("/mnt/a/photos2", inside="photos2")
    register("first", DRIVE, "/mnt/a/photos")
    register("second", DRIVE, "/mnt/a/photos2")


def test_same_files_at_new_mount_are_rejected(probe, register) -> None:
    probe.put("/mnt/a/photos")
    register("first", DRIVE, "/mnt/a/photos")
    probe.remove("/mnt/a/photos")
    probe.put("/media/new/photos")
    with pytest.raises(SourceOverlap):
        register("second", DRIVE, "/media/new/photos")


def test_no_uuid_needs_confirmation(store, probe, register) -> None:
    probe.put("/mnt/a", uuid=None)
    with pytest.raises(ConfirmationRequired):
        register("x", DRIVE, "/mnt/a")
    assert store.committed == {}

    source = register("x", DRIVE, "/mnt/a", confirm_path_only=True)
    assert source.volume is None


def test_disconnect_keeps_source(store, probe, register, check) -> None:
    probe.put("/mnt/a")
    source = register("x", DRIVE, "/mnt/a")
    probe.remove("/mnt/a")
    assert check(source.id).availability is Availability.UNAVAILABLE
    assert store.committed[source.id].last_seen_at == NOW


def test_different_volume_is_a_mismatch(probe, register, check) -> None:
    probe.put("/mnt/a")
    source = register("x", DRIVE, "/mnt/a")
    probe.put("/mnt/a", uuid="B")
    assert check(source.id).availability is Availability.IDENTITY_MISMATCH


def test_leftover_mount_folder_is_unavailable(probe, register, check) -> None:
    probe.put("/mnt/a")
    source = register("x", DRIVE, "/mnt/a")
    probe.put("/mnt/a", uuid="SYSTEM", inside="mnt/a", is_empty=True)
    assert check(source.id).availability is Availability.UNAVAILABLE


def test_moved_volume_is_found(store, probe, register, check) -> None:
    probe.put("/mnt/a")
    source = register("x", DRIVE, "/mnt/a")
    probe.remove("/mnt/a")
    probe.put("/media/new")
    assert check(source.id).root_path == "/media/new"
    assert store.committed[source.id].availability is Availability.AVAILABLE


def test_path_only_source_follows_the_path(probe, register, check) -> None:
    probe.put("/mnt/a", uuid=None)
    source = register("x", DRIVE, "/mnt/a", confirm_path_only=True)
    probe.remove("/mnt/a")
    assert check(source.id).availability is Availability.UNAVAILABLE
    probe.put("/mnt/a", uuid=None)
    assert check(source.id).availability is Availability.AVAILABLE


def test_unknown_source(check) -> None:
    with pytest.raises(SourceNotFound):
        check(SourceId("nope"))
