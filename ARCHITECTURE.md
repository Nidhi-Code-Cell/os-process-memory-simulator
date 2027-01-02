# System Architecture

## 1. Design Philosophy

The **Interactive OS Process & Memory Management Simulator** follows a strict three-tier, simulation-only architecture:

1. **Deterministic C11 Core (`engine/`)** — Owns all data structures, OS algorithms, state transitions, and mathematical metrics. No I/O, no HTTP, no UI, no real OS process spawning.
2. **Thin Python/FastAPI Orchestration Layer (`backend/`)** — Validates user workloads with Pydantic, invokes the compiled C shared library (`libossim`) via `ctypes`, formats JSON responses, and handles multi-algorithm comparison requests.
3. **Interactive React + Recharts UI (`frontend/`)** — Lets users author workloads, run simulations, inspect step-by-step timelines, and compare algorithms side by side.

All modules operate **independently first** (Process Management vs. Memory Management) and connect through a clean **Integration Coordinator** once both modules pass unit tests.

---

## 2. High-Level Architecture Diagram

```mermaid
flowchart LR
    UI["React + Recharts UI<br/>(frontend/)"] -->|"REST JSON"| API["FastAPI Routes & Schemas<br/>(backend/app/)"]
    API --> SVC["Simulation Service<br/>(Comparison & Validation)"]
    SVC --> BRIDGE["ctypes Bridge<br/>(backend/app/bridge/engine.py)"]
    BRIDGE -->|"C ABI (ossim/api.h)"| ENGINE["libossim (C11 Engine)<br/>(engine/)"]

    subgraph ENGINE_MODS["C Engine Modules"]
        direction TB
        PROC["Process & Ready Queue"]
        SCHED["CPU Schedulers<br/>FCFS · SJF · SRTF · Priority · RR"]
        MEM["Contiguous Allocator<br/>First · Best · Worst Fit"]
        PAGE["Paging & Page Tables<br/>Address Translation"]
        REPL["Page Replacement<br/>FIFO · LRU · Optimal"]
        MET["Metrics Calculator"]
        INT["Integration Coordinator"]
    end

    ENGINE --- ENGINE_MODS
```

---

## 3. Module Responsibilities

### 3.1 C Simulation Engine (`engine/`)

| Module / Header | Responsibility |
|---|---|
| `ossim/export.h` | Cross-platform shared library symbol export (`OSSIM_API`) for Windows DLL / Linux `.so` / macOS `.dylib`. |
| `ossim/types.h` | Fixed-width types, status codes (`OSSIM_OK`, `OSSIM_ERR_*`), enums for algorithms and states, shared result structs. |
| `ossim/process.h` | `ossim_process_t` (PID, arrival, burst, priority, memory req, remaining time, state), state transition validator, ready queue. |
| `ossim/scheduler.h` | Independent, reusable CPU schedulers: FCFS, SJF, SRTF, Priority (preemptive & non-preemptive), Round Robin. Produces execution timeline slices (Gantt segments) and context switch counts. |
| `ossim/memory.h` | Contiguous memory block list, First/Best/Worst Fit allocation, deallocation with adjacent free-block coalescing, internal/external fragmentation metrics. |
| `ossim/paging.h` | Page/frame model, per-process page table (`valid`, `frame_no`, `dirty`, `referenced`), logical-to-physical translation, page fault detection. |
| `ossim/replacement.h` | FIFO, LRU, and Optimal page replacement engines producing step-by-step frame snapshots, hit/fault flags, fault count, and fault ratio. |
| `ossim/metrics.h` | Waiting time, turnaround time, response time, averages, CPU utilization, throughput, context switches, fragmentation ratios, page fault ratio. |
| `ossim/api.h` | Stable, flat C ABI entrypoints called by Python `ctypes`. Owns memory returned by C via explicit `ossim_free_*` helpers so callers never mix allocators. |
| `src/integration/` | Modular coordinator combining process arrival, memory allocation request, ready-queue admission, CPU dispatch, and memory release on termination. |

### 3.2 Python Backend (`backend/`)

| Folder | Responsibility |
|---|---|
| `app/main.py` | FastAPI application factory, CORS configuration, router registration, `/health` endpoint. |
| `app/config.py` | Environment-driven settings (`OSSIM_LIB_PATH`, allowed origins, limits). |
| `app/bridge/engine.py` | Loads `libossim` via `ctypes`, maps C structs/enums, translates non-zero status codes into Python exceptions. |
| `app/schemas/` | Pydantic v2 request/response models mirroring `docs/api-contract.md`. |
| `app/services/` | Orchestrates single runs and multi-algorithm comparison runs using the same workload snapshot. |
| `app/routes/` | Thin FastAPI routers (`/api/v1/scheduling`, `/api/v1/memory`, `/api/v1/paging`, `/api/v1/integrated`). |

### 3.3 React Frontend (`frontend/`)

| Folder | Responsibility |
|---|---|
| `src/pages/` | Top-level views: Scheduling Lab, Memory Allocation Lab, Paging & Replacement Lab, Integrated Simulator, Comparison Dashboard. |
| `src/components/` | Reusable UI components: ProcessForm, GanttChart, ReadyQueueView, MemoryBar, PageTableView, ReplacementGrid, MetricsCards, ComparisonChart (Recharts). |
| `src/services/` | Typed HTTP client wrappers talking to the FastAPI backend. |

---

## 4. Process Lifecycle & Valid State Transitions

```mermaid
stateDiagram-v2
    [*] --> NEW
    NEW --> READY: Admitted (memory allocated in integrated mode)
    READY --> RUNNING: Dispatched by CPU scheduler
    RUNNING --> READY: Preempted / time quantum expired
    RUNNING --> WAITING: Blocked (I/O or memory wait)
    WAITING --> READY: Event complete / memory available
    RUNNING --> TERMINATED: Remaining burst == 0 (memory released)
    TERMINATED --> [*]
```

Any transition outside this diagram must be rejected by the C engine with `OSSIM_ERR_INVALID_STATE`.

---

## 5. Integrated Simulation Loop (Module 1 + Module 2)

1. At tick `t`, collect all processes with `arrival_time == t` into `NEW`.
2. For each waiting/new process, request `memory_required` from the contiguous allocator (or frame allocator).
   - If allocation succeeds → transition to `READY` and enqueue.
   - If insufficient memory → remain in `WAITING` (or `NEW` queue) until a process terminates and frees memory.
3. Run the selected CPU scheduler step to pick/preempt the `RUNNING` process.
4. When a process reaches `remaining_time == 0`, transition to `TERMINATED`, record completion metrics, and release its memory (coalescing adjacent free blocks).
5. Re-check waiting processes whenever memory is freed.
6. Record a synchronized snapshot (process states + ready queue + memory map) for visualization.

---

## 6. Key Engineering Invariants

- **Determinism:** Given identical inputs and algorithm options, the C engine produces byte-for-byte identical outputs.
- **Tie-breaking:** Equal arrival times break ties deterministically by `pid` (ascending), unless a task explicitly specifies another rule.
- **Memory safety:** Every `ossim_alloc_*` / `ossim_run_*` result allocated in C must have a matching `ossim_free_*` function called by the Python bridge in a `try/finally` block.
- **Separation of concerns:** No business logic in FastAPI routes; no OS algorithms in Python or JavaScript.
- **Edge cases handled in C:** Empty workloads, zero idle time vs. idle gaps, equal arrival times, preemption at exact arrival boundaries, single-process workloads, quantum ≥ max burst, insufficient memory, duplicate page references, 1-frame page tables.

---

## 7. Reference Educational Sources

- Silberschatz, Galvin, Gagne — *Operating System Concepts* (10th ed.)
- Arpaci-Dusseau & Arpaci-Dusseau — *Operating Systems: Three Easy Pieces (OSTEP)*
- Tanenbaum & Bos — *Modern Operating Systems*
- Python `ctypes` documentation: https://docs.python.org/3/library/ctypes.html
- FastAPI documentation: https://fastapi.tiangolo.com/
- CMake documentation: https://cmake.org/cmake/help/latest/
- Recharts documentation: https://recharts.org/
