# CI audit — aicli-hub

Last detected failure: test (3.11): The strategy configuration was canceled because "test._3_12" failed · test (3.10): The strategy configuration was canceled because "test._3_12" failed · test (3.12): error: backend-unavailable

## Verification checklist
- `permissions: contents: read` in workflow
- `cache:` only when a lockfile is committed (npm / pnpm / yarn / pip / Cargo.lock)
- Build and test commands match the detected stack (Python)
- No secrets in env; no dependency upgrade before CI is green

## Local reproduction
```
python -m venv .venv
```
