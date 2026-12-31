"""Tables as the code expects them. Migrations must match."""

from sqlalchemy import CheckConstraint, Column, Index, MetaData, String, Table

from photo_manager.domain.sources import Availability, SourceType

metadata = MetaData()


def _one_of(column: str, values: type[SourceType] | type[Availability]) -> str:
    allowed = ", ".join(f"'{value.value}'" for value in values)
    return f"{column} IN ({allowed})"


photo_sources = Table(
    "photo_sources",
    metadata,
    Column("id", String, primary_key=True),
    Column("name", String, nullable=False),
    Column("source_type", String, nullable=False),
    Column("root_path", String, nullable=False),
    Column("volume_uuid", String),
    Column("path_in_volume", String),
    Column("availability", String, nullable=False),
    Column("last_seen_at", String),
    Column("created_at", String, nullable=False),
    CheckConstraint(
        _one_of("source_type", SourceType), name="ck_photo_sources_type"
    ),
    CheckConstraint(
        _one_of("availability", Availability),
        name="ck_photo_sources_availability",
    ),
    Index("ix_photo_sources_volume_uuid", "volume_uuid"),
)
