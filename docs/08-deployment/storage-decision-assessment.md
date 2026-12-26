# Storage Decision Assessment (`ADR-008`)

## Options Compared
| Criterion | Option 1: Single Instance + Persistent Private Disk | Option 2: Private S3-Compatible Object Storage (S3 / Cloudflare R2) |
|---|---|---|
| **Operational Complexity** | Low (mount volume at `UPLOAD_DIR`) | Medium (bucket, IAM credentials, `StorageAdapter` S3 implementation) |
| **Durability** | Depends on host volume snapshots | High (managed object durability + bucket versioning) |
| **Multi-Instance Scaling** | Not supported (local disk per instance) | Fully supported |
| **Security** | Private filesystem, UUID keys, backend auth | Private bucket, server-side IAM, backend auth / short-lived signed URLs |

## ADR-008 Status
**Proposed / Unresolved** — No cloud storage provider or bucket was created. Cloud multi-instance deployment remains blocked until the owner approves Option 1 (single-instance persistent disk) or Option 2 (S3/R2).
