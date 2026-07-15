# Security Policy & Auditing

## Secure Standards
This repository adheres to the Pod Security Standards (PSS) **Restricted** profile:
- Containers run with a non-root UID.
- Containers drop all privileges.
- Root filesystems are mounted read-only.
- All secrets are injected through environment variables.
