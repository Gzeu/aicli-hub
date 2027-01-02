# CI audit — aicli-hub

Last detected failure: test (3.11), test (3.12), test (3.10), test (3.12), test (3.10), test (3.11)

## Verification checklist
- `permissions: contents: read` in workflow
- `cache:` only when a lockfile is committed (npm / pnpm / yarn / pip / Cargo.lock)
- Build and test commands match the detected stack (Python)
- No secrets in env; no dependency upgrade before CI is green

## Local reproduction
```
python -m venv .venv
```
