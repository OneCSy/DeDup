"""Alembic entry point. `open_database` supplies the connection."""

from alembic import context

from photo_manager.infrastructure.schema import metadata

context.configure(
    connection=context.config.attributes["connection"],
    target_metadata=metadata,
)
with context.begin_transaction():
    context.run_migrations()
