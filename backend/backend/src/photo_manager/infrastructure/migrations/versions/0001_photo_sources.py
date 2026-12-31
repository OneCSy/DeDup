"""Create photo_sources."""

import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None


def upgrade() -> None:
    op.create_table(
        "photo_sources",
        sa.Column("id", sa.String, primary_key=True),
        sa.Column("name", sa.String, nullable=False),
        sa.Column("source_type", sa.String, nullable=False),
        sa.Column("root_path", sa.String, nullable=False),
        sa.Column("volume_uuid", sa.String),
        sa.Column("path_in_volume", sa.String),
        sa.Column("availability", sa.String, nullable=False),
        sa.Column("last_seen_at", sa.String),
        sa.Column("created_at", sa.String, nullable=False),
        sa.CheckConstraint(
            "source_type IN ('external_drive', 'google_takeout')",
            name="ck_photo_sources_type",
        ),
        sa.CheckConstraint(
            "availability IN ('available', 'unavailable', 'identity_mismatch')",
            name="ck_photo_sources_availability",
        ),
    )
    op.create_index(
        "ix_photo_sources_volume_uuid", "photo_sources", ["volume_uuid"]
    )


def downgrade() -> None:
    op.drop_table("photo_sources")
