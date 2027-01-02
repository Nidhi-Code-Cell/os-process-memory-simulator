# PROJECT.md — Interactive OS Process & Memory Management Simulator

A plain-language guide to **what this project is**, **why it is built this way**, and **how all the pieces work together**.

---

## 1. What Is This Project?

The **Interactive OS Process & Memory Management Simulator** is a web application that lets users experiment with how an operating system manages:

- **Processes & CPU Scheduling** — how a CPU decides which process runs next.
- **Memory Allocation** — how RAM is assigned to and freed from processes.
- **Paging & Virtual Memory** — how logical addresses map to physical frames and what happens when memory is full.
- **Performance Comparisons** — running the exact same workload on different algorithms and comparing the numbers visually.

> **Important:** This is a **pure simulation**. It does **not** create or control real OS processes on your computer. Every process, queue, memory block, and page table exists only as data structures inside our simulation engine.

---

## 2. Core Features

### Module 1 — Process Management & CPU Scheduling
- **Process Creation:** Add processes with PID, arrival time, CPU burst time, priority, and memory requirement.
- **Process Lifecycle:** Track valid transitions between `New`, `Ready`, `Running`, `Waiting`, and `Terminated`.
- **Scheduling Algorithms:**
  - First Come First Serve (**FCFS**)
  - Shortest Job First (**SJF**, non-preemptive)
  - Shortest Remaining Time First (**SRTF**, preemptive)
  - **Priority Scheduling** (both non-preemptive and preemptive)
  - **Round Robin** (configurable time quantum)
- **Visualizations & Metrics:** Interactive Gantt chart, ready queue view, state transitions, waiting time, turnaround time, response time, averages, CPU utilization, throughput, context-switch count, and side-by-side algorithm comparison.

### Module 2 — Memory Management & Virtual Memory
- **Contiguous Memory Allocation:** First Fit, Best Fit, Worst Fit, dynamic allocation/deallocation with coalescing, block layout visualization, free/allocated tracking, internal and external fragmentation.
- **Paging & Virtual Memory:** Pages, frames, page tables, logical-to-physical address translation, and page fault detection.
- **Page Replacement Algorithms:** FIFO, LRU, and Optimal — step-by-step frame snapshots, hit/fault tracking, page fault count, fault ratio, and algorithm comparison on the same reference string.

### Integrated Mode (Module 1 + Module 2)
Once both modules work independently, an **Integration Coordinator** connects them:
1. A process arrives and requests memory.
2. The memory manager tries to allocate memory.
3. If memory is available, the process enters the `Ready` queue; otherwise it waits.
4. The CPU scheduler picks the next process to run.
5. When a process terminates, its memory is freed (and adjacent free blocks merge).
6. Waiting processes are checked again whenever memory is released.

---

## 3. How the Technology Pieces Fit Together

Think of the project as **three clean layers**:

| Layer | Technology | Role in Plain English |
|---|---|---|
| **Core Engine (`engine/`)** | **C11** + **CMake** → **`libossim`** | The "mini OS math brain." Runs all scheduling, memory, paging, replacement, and metric calculations deterministically. |
| **Bridge** | **`ctypes`** (Python stdlib) | The translator that lets Python call functions inside the compiled C library (`libossim.so` / `ossim.dll`). |
| **Backend (`backend/`)** | **Python + FastAPI** | The API server. Validates user inputs, passes them to C via `ctypes`, and sends JSON results back to the browser. |
| **Frontend (`frontend/`)** | **React + Vite + Recharts** | The interactive UI. Lets users create workloads, trigger simulations, inspect timelines/memory maps, and view comparison charts. |
| **Testing & Quality** | **CTest + `pytest` + `ruff`** | Verifies C algorithms directly and tests the Python bridge/API layer. |
| **Environment & CI** | **Docker + GitHub Actions** | Ensures everyone (and CI on every push) builds and tests with the exact same toolchain. |

### Key Terms Explained
- **`ossim`:** Short for **OS Simulator** — the folder/prefix used for the C engine's public headers (`engine/include/ossim/`) and functions (`ossim_*`).
- **`libossim`:** The single compiled shared library built from `engine/` (`libossim.so` on Linux/Docker, `ossim.dll` on Windows, `libossim.dylib` on macOS).
- **`CMake`:** The build tool that compiles the C files into `libossim` and runs C unit tests via `ctest`.
- **`ctypes`:** Python's built-in module for loading `libossim`, converting Python data to C structs, calling `ossim_*` functions, and reading results back.
- **`Recharts`:** The React charting library used for performance comparison graphs (waiting/turnaround times, CPU utilization, page fault ratios).

---

## 4. What the `engine/include/ossim/` Headers Do

| Header | Responsibility |
|---|---|
| `export.h` | Defines `OSSIM_API` so functions export cleanly across Windows/Linux/macOS shared libraries. |
| `types.h` | Shared enums and status codes (`OSSIM_OK`, errors, process states, algorithm IDs). |
| `process.h` | Process struct (`ossim_process_t`), state transition validation, and ready queue interface. |
| `scheduler.h` | Scheduling output types (e.g. `ossim_gantt_slice_t`) and scheduler declarations. |
| `memory.h` | Contiguous memory block struct (`ossim_mem_block_t`) and allocator declarations. |
| `paging.h` | Page table entry (`ossim_page_entry_t`) and address translation declarations. |
| `replacement.h` | Page replacement metrics and FIFO/LRU/Optimal declarations. |
| `metrics.h` | Scheduling & memory aggregate metrics structs. |
| `api.h` | The single public C ABI doorway that Python `ctypes` calls (e.g. `ossim_version()` today, `ossim_run_*` and `ossim_free_*` in later phases). |

---

## 5. How the Project Works End-to-End

Example: a user enters 3 processes, selects **Round Robin (`quantum = 2`)**, and clicks **Run Simulation**:

```text
1. React (Browser)
   └─ Sends POST /api/v1/scheduling/run with JSON workload
        │
        ▼
2. FastAPI (Python)
   └─ Validates inputs with Pydantic (rejects negative burst, quantum <= 0, etc.)
   └─ Calls the scheduling service
        │
        ▼
3. ctypes Bridge (backend/app/bridge/engine.py)
   └─ Converts Python list into a C array of ossim_process_t
   └─ Calls ossim_run_scheduler(...) inside libossim
        │
        ▼
4. C Engine (libossim)
   └─ Runs Round Robin using ready queue + state transitions
   └─ Builds Gantt slices and computes all performance metrics
   └─ Returns a pointer to the result struct
        │
        ▼
5. ctypes Bridge (Python)
   └─ Copies the C result into Python dicts/lists
   └─ Calls ossim_free_schedule_result(...) in a finally block (prevents memory leaks)
        │
        ▼
6. FastAPI → React
   └─ Returns JSON response
   └─ Browser renders the interactive Gantt chart, metrics cards, and Recharts comparisons
```

---

## 6. How We Build It (Roadmap & Workflow)

The project is currently at the **starter foundation** stage (`Phase 1` complete — no simulation algorithms yet). All remaining work is broken into small, dependency-ordered tasks in [TASK.md](TASK.md):

1. **Phases 2–7:** Process lifecycle, ready queue, CPU schedulers (FCFS, SJF, SRTF, Priority, RR), metrics, C ABI, `ctypes` bridge, FastAPI endpoints.
2. **Phases 8–12:** Contiguous memory allocation (First/Best/Worst Fit), fragmentation, paging & address translation, page replacement (FIFO/LRU/Optimal), memory APIs.
3. **Phase 13:** Modular integration of Process + Memory management.
4. **Phase 14:** Interactive React UI & Recharts comparison dashboard.
5. **Phase 15:** Edge-case QA, memory leak checks (ASan/Valgrind), Docker polish.

### Task Workflow
- Create one branch per task from `TASK.md`: `task/<ID>-<short-name>`.
- Implement **only that task** with unit tests (use Kiro with `.kiro/steering/` loaded automatically).
- Push to GitHub → `.github/workflows/ci.yml` automatically runs `engine` (CMake + CTest), `backend` (`ruff` + `pytest`), and `frontend` (`npm run build`).
- Open a PR → wait for all 3 CI jobs to pass → **Squash and merge** into `main`.

---

## 7. Related Docs
- [README.md](README.md) — Quickstart & setup commands
- [ARCHITECTURE.md](ARCHITECTURE.md) — Technical system design, state machine, invariants
- [TECH_STACK.md](TECH_STACK.md) — Technology rationale & alternatives
- [TASK.md](TASK.md) — Detailed 15-phase implementation roadmap
- [CONTRIBUTING.md](CONTRIBUTING.md) — Branching, CI runs & merge guide
- [docs/api-contract.md](docs/api-contract.md) — Planned REST API & C ABI contract
