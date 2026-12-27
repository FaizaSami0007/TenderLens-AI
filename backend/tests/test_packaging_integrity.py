"""Packaging and import regression checks for critical backend source modules."""

from pathlib import Path


def test_storage_package_source_files_present_and_importable() -> None:
    """Ensure app.services.storage is not accidentally excluded and imports cleanly."""
    backend_root = Path(__file__).resolve().parents[1]
    storage_dir = backend_root / "app" / "services" / "storage"

    assert (storage_dir / "__init__.py").is_file()
    assert (storage_dir / "base.py").is_file()
    assert (storage_dir / "local.py").is_file()
    assert (storage_dir / "s3.py").is_file()

    from app.main import app
    from app.services.storage import (
        LocalStorageAdapter,
        S3StorageAdapter,
        StorageAdapter,
        get_storage_adapter,
    )

    assert LocalStorageAdapter is not None
    assert S3StorageAdapter is not None
    assert get_storage_adapter is not None
    assert StorageAdapter is not None
    assert app.title == "TenderLens AI"
