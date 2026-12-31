"""Folders the app writes to (decisions 0002 and 0006)."""

from pathlib import Path

# infrastructure -> photo_manager -> src -> backend -> repo root.
# Needs an editable install (`pip install -e`).
REPO_ROOT = Path(__file__).resolve().parents[4]

DATABASE_FOLDER = REPO_ROOT.parent / "database"
DATABASE_FILE = DATABASE_FOLDER / "photo_manager.db"
PREVIEW_FOLDER = Path.home() / ".cache" / "photo-manager" / "previews"
