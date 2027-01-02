# Technology Stack

This document explains each technology choice for the **Interactive OS Process & Memory Management Simulator**, its exact responsibility, and why it was selected.

---

## Stack Summary

| Layer | Technology | Responsibility |
|---|---|---|
| **Core Simulation Engine** | **C (C11)** | Process structs, states, ready queues, CPU scheduling (FCFS/SJF/SRTF/Priority/RR), contiguous memory allocation (First/Best/Worst Fit), paging & address translation, page replacement (FIFO/LRU/Optimal), performance metrics |
| **Build System (C)** | **CMake (≥ 3.16)** | Cross-platform compilation of `libossim` shared library (`.dll` / `.so` / `.dylib`) and CTest unit tests |
| **Python / C Bridge** | **`ctypes`** (stdlib) | Zero-dependency FFI connecting Python to the compiled C ABI (`ossim/api.h`) |
| **Backend Orchestration** | **Python 3.11+ & FastAPI** | REST APIs, Pydantic v2 validation, algorithm comparison orchestration, OpenAPI docs |
| **Frontend** | **React 18 + Vite** | Interactive workload builders, Gantt chart, ready queue, memory blocks, page tables |
| **Visualizations** | **Recharts** | Performance comparison bar/line charts, utilization gauges, page fault ratio charts |
| **Testing** | **CTest + C unit tests & `pytest`** | Independent verification of C algorithms and Python API/bridge behavior |
| **Linting / Quality** | **Compiler warnings (`-Wall -Wextra`) & `ruff`** | Catch bugs early across C and Python |
| **Environment** | **Docker & Docker Compose** | Reproducible dev environment bundling C compiler, Python, and Node |
| **CI/CD** | **GitHub Actions** | Automated build and test checks on every push and pull request |

---

## Rationale & Trade-Offs

### Why C11 for the Core Engine?
- Matches how real OS kernels model PCBs, queues, memory blocks, and page tables.
- Forces explicit handling of memory layout, ownership, and edge cases.
- Compiles into a fast, portable shared library with deterministic execution.
- **Trade-off:** Extra boilerplate compared to pure Python (headers, build step, FFI structs). Mitigated by a small, flat C ABI in `engine/include/ossim/api.h` and CTest smoke tests.

### Why `ctypes` instead of CFFI or pybind11?
- Built into Python's standard library — zero compiler dependency when installing Python packages.
- Straightforward mapping for flat C structs and functions exposed in `ossim/api.h`.
- **When to reconsider:** If struct marshaling becomes verbose in Phase 13+, `cffi` in ABI mode can be evaluated without changing the C engine.

### Why FastAPI + Pydantic?
- Automatic request/response validation before bad inputs ever reach C code.
- Interactive Swagger/OpenAPI docs at `/docs` make manual testing fast during development.
- Clean separation between routes, services, schemas, and the C bridge.

### Why React + Vite + Recharts?
- Fast dev server and clean component model for interactive visualizations.
- Recharts integrates declaratively with React for comparison charts (waiting/turnaround times, CPU utilization, page fault ratios).
- For specialized layouts (Gantt timeline blocks, contiguous memory block map, page replacement frame grid), lightweight custom HTML/CSS/SVG components keep interactivity crisp and avoid fighting chart-library constraints.

### Why CMake + Docker?
- CMake works natively on Windows (MSVC/MinGW), Linux (GCC/Clang), and macOS.
- Docker ensures every contributor and CI runner executes against the same compiler, Python, and Node versions.

### Alternatives Considered
| Alternative | Why Not Selected |
|---|---|
| Pure Python engine | Does not satisfy the C engine responsibility requirement and misses low-level systems learning goals. |
| Node.js / Express backend | Python pairs more naturally with `ctypes`, `pytest`, and scientific/OS coursework tooling. |
| Next.js | SSR adds unnecessary complexity for a client-driven simulator backed by FastAPI. |
| Heavyweight C test frameworks (GTest) | A minimal C11 test runner with `assert`-style macros + CTest keeps builds instant and dependency-free. |
