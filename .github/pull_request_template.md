## Task ID
- `TASK.md` ID: `<!-- e.g., P-01 -->`

## Summary
- <!-- What changed and why -->

## Verification Checklist
- [ ] C engine builds and passes `ctest --test-dir engine/build --output-on-failure` (if `engine/` touched)
- [ ] Backend passes `ruff check app tests` and `pytest` (if `backend/` touched)
- [ ] Frontend passes `npm run build` (if `frontend/` touched)
- [ ] Only one task/scope included in this PR
- [ ] All 3 GitHub Actions CI jobs (`engine`, `backend`, `frontend`) are green
- [ ] Docs updated if public API, schema, or C ABI changed
