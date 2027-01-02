# Structure Steering — Repository Layout & Naming

## Folder Boundaries
- `engine/include/ossim/` — Public C headers (`export.h`, `types.h`, `process.h`, `scheduler.h`, `memory.h`, `paging.h`, `replacement.h`, `metrics.h`, `api.h`).
- `engine/src/` — C implementations grouped by module: `process.c`, `api.c`, `scheduling/`, `memory/`, `replacement/`, `integration/`.
- `engine/tests/` — CTest unit tests (`test_*.c`), one focused file per module or algorithm.
- `backend/app/bridge/` — `ctypes` loader and C ABI bindings (`engine.py`).
- `backend/app/schemas/` — Pydantic v2 request/response models.
- `backend/app/services/` — Orchestration and multi-algorithm comparisons.
- `backend/app/routes/` — FastAPI routers under `/api/v1/*`.
- `backend/tests/` — `pytest` unit and API tests.
- `frontend/src/pages/` — Lab pages (Scheduling, Memory, Paging, Integrated, Compare).
- `frontend/src/components/` — Reusable UI and Recharts components.
- `frontend/src/services/` — REST API client wrappers.
- `docs/` — Contract and reference docs (`api-contract.md`).

## Naming & Git Conventions
- C exported symbols: `ossim_<verb>_<noun>`, annotated with `OSSIM_API`.
- C types: `ossim_<name>_t`; enums: `OSSIM_<CATEGORY>_<NAME>`.
- Branches: `task/<TASK-ID>-<short-name>` (e.g., `task/S-01-fcfs-scheduler`).
- Commits: Conventional Commits (`feat(engine): ...`, `test(backend): ...`, `docs: ...`).
- Never push directly to `main`; merge via PR after all CI jobs pass.
