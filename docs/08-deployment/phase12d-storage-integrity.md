# Phase 12D Storage Integrity & Consistency (`scripts/check_storage_integrity.py`)

## Read-Only Integrity Checks
`scripts/check_storage_integrity.py` inspects `CompanyDocument` and `TenderDocument` rows against `UPLOAD_DIR` without modifying or deleting any file or database record:
1. **Missing active files:** Active DB records (`processing_status != 'deleted'`) whose `storage_key` is absent on disk (exits `1` if any missing).
2. **Residual deleted files:** Deleted DB records whose file still remains on disk.
3. **Unreferenced files:** Files under `UPLOAD_DIR` with no matching `storage_key` in PostgreSQL (e.g., interrupted writes).

## Consistent Recovery Set Rule
Restore PostgreSQL and `UPLOAD_DIR` from the **same daily backup window** (`<= 24h` RPO) and run `python scripts/check_storage_integrity.py` before reopening traffic.
