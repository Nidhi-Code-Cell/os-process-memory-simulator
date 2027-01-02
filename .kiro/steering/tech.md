# Tech Steering — Stack & Coding Standards

## Required Stack
- **Core Simulation Engine (`engine/`):** C11 built with CMake (≥ 3.16) as shared library `libossim`. Compile cleanly with `-Wall -Wextra` (GCC/Clang) or `/W4` (MSVC). Unit tests via CTest.
- **Python Bridge:** Standard library `ctypes` mapping flat C ABI functions from `engine/include/ossim/api.h`. Always free C-allocated buffers in `try/finally` blocks using paired `ossim_free_*` functions.
- **Backend (`backend/`):** Python 3.11+, FastAPI, Pydantic v2, `ruff`, `pytest`.
- **Frontend (`frontend/`):** React 18, Vite, Recharts.
- **Environment:** Docker & Docker Compose.
- **CI:** GitHub Actions (`.github/workflows/ci.yml`).

## Layer Rules
- **All OS algorithms and metrics belong in C (`engine/`).** Do not re-implement scheduling, allocation, paging, or page replacement algorithms in Python or JavaScript.
- **FastAPI routes stay thin:** validate inputs with Pydantic, call a service, return JSON.
- **Frontend only visualizes:** no algorithm math inside React components.
- **Avoid unnecessary dependencies:** prefer standard library and already-declared packages.

## Required Verification Commands
- C Engine: `cmake -S engine -B engine/build && cmake --build engine/build && ctest --test-dir engine/build --output-on-failure`
- Backend: `cd backend && ruff check app tests && pytest`
- Frontend: `cd frontend && npm run build`
