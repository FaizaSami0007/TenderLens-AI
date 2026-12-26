"""Read-only storage integrity audit between PostgreSQL records and UPLOAD_DIR.

Never modifies or deletes any database record or filesystem object.
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from sqlalchemy import select

from app.core.config import get_settings
from app.db.session import SessionLocal
from app.models.company_document import CompanyDocument
from app.models.tender_document import TenderDocument


def main() -> int:
    settings = get_settings()
    upload_root = Path(settings.UPLOAD_DIR).resolve()
    print(f"UPLOAD_DIR={upload_root} exists={upload_root.exists()}")

    db = SessionLocal()
    try:
        comp_docs = list(db.scalars(select(CompanyDocument)))
        tend_docs = list(db.scalars(select(TenderDocument)))
    finally:
        db.close()

    active_keys: set[str] = set()
    deleted_keys: set[str] = set()
    missing_active: list[str] = []
    residual_deleted: list[str] = []

    for label, docs in (("company_documents", comp_docs), ("tender_documents", tend_docs)):
        for doc in docs:
            target = (upload_root / doc.storage_key).resolve()
            if doc.processing_status == "deleted":
                deleted_keys.add(doc.storage_key)
                if target.exists():
                    residual_deleted.append(f"{label}:{doc.id}:{doc.storage_key}")
            else:
                active_keys.add(doc.storage_key)
                if not target.exists():
                    missing_active.append(f"{label}:{doc.id}:{doc.storage_key}")

    unreferenced_files: list[str] = []
    if upload_root.exists():
        for root_dir, _, files in os.walk(upload_root):
            for fn in files:
                full = Path(root_dir) / fn
                rel = full.relative_to(upload_root).as_posix()
                if rel not in active_keys and rel not in deleted_keys:
                    unreferenced_files.append(rel)

    print(f"ACTIVE_RECORDS={len(active_keys)}")
    print(f"MISSING_ACTIVE_FILES={len(missing_active)}")
    print(f"RESIDUAL_DELETED_FILES={len(residual_deleted)}")
    print(f"UNREFERENCED_FILES={len(unreferenced_files)}")
    return 1 if missing_active else 0


if __name__ == "__main__":
    sys.exit(main())
