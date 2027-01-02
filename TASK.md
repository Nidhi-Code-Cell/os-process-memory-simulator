# Implementation Roadmap (`TASK.md`)

Complete, dependency-ordered development plan for the **Interactive OS Process & Memory Management Simulator**.

- **MVP tasks (`[MVP]`)**: Required for a working end-to-end simulator (core process lifecycle, FCFS/SJF/RR, First/Best Fit, basic paging, FIFO/LRU, metrics, API, core UI).
- **Advanced tasks (`[ADV]`)**: Preemption variants, Optimal replacement, Worst Fit, integrated mode, rich comparisons, benchmarking, Docker polish.

> **Workflow rule:** Implement **one task per branch** (`task/<ID>-<short-name>`), keep CI green, and merge via Pull Request. See [CONTRIBUTING.md](CONTRIBUTING.md).

---

## Phase Overview

| Phase | Title | Tier | Tasks |
|---|---|---|---|
| 1 | Project Setup & Foundation | MVP | `F-01` – `F-04` |
| 2 | Process Creation & Lifecycle (C) | MVP | `P-01` – `P-03` |
| 3 | FCFS Scheduling (C) | MVP | `S-01` |
| 4 | SJF & SRTF Scheduling (C) | MVP / ADV | `S-02` – `S-03` |
| 5 | Priority Scheduling (C) | ADV | `S-04` – `S-05` |
| 6 | Round Robin Scheduling (C) | MVP | `S-06` |
| 7 | Process Metrics, Timeline & Backend API | MVP / ADV | `M-01` – `M-03` |
| 8 | Contiguous Memory Allocation (C) | MVP / ADV | `MEM-01` – `MEM-03` |
| 9 | Fragmentation Calculations (C) | MVP | `MEM-04` |
| 10 | Paging & Page Tables (C) | MVP | `PG-01` – `PG-02` |
| 11 | Page Replacement Algorithms (C) | MVP / ADV | `PR-01` – `PR-03` |
| 12 | Memory Metrics, Bridge & Backend API | MVP / ADV | `MEM-05` – `MEM-06` |
| 13 | Integration of Process & Memory Modules | ADV | `INT-01` – `INT-02` |
| 14 | Frontend Integration & UX (React + Recharts) | MVP / ADV | `UI-01` – `UI-05` |
| 15 | Testing, Validation, Benchmarking & Polish | MVP / ADV | `QA-01` – `QA-03` |

---

## Phase 1: Project Setup & Foundation

### `F-01` `[MVP]` — Repository, Docs & Kiro Configuration
- **Status:** Complete (starter setup)
- **Objective:** Establish repo layout, architecture docs, Kiro steering/hooks, CI workflow, and contributor guide.
- **Expected files:** `README.md`, `ARCHITECTURE.md`, `TECH_STACK.md`, `TASK.md`, `CONTRIBUTING.md`, `.kiro/`, `.github/workflows/ci.yml`
- **Dependencies:** None
- **Acceptance Criteria:** All docs are consistent and CI workflow is valid YAML.
- **Definition of Done:** Committed to repo with green CI.

### `F-02` `[MVP]` — C Engine Build Skeleton & Smoke Test
- **Status:** Complete (starter setup)
- **Objective:** Configure CMake to compile `libossim` as a shared library with public headers and a passing CTest smoke test.
- **Expected files:** `engine/CMakeLists.txt`, `engine/include/ossim/*.h`, `engine/src/api.c`, `engine/src/process.c`, `engine/tests/CMakeLists.txt`, `engine/tests/test_smoke.c`
- **Dependencies:** `F-01`
- **Acceptance Criteria:** `cmake -S engine -B engine/build && cmake --build engine/build && ctest --test-dir engine/build --output-on-failure` succeeds.
- **Test Cases:** `test_smoke.c` verifies `ossim_version()` returns a non-empty string.
- **Definition of Done:** Builds cleanly with `-Wall -Wextra` (or `/W4` on MSVC) and passes CI `engine` job.

### `F-03` `[MVP]` — FastAPI Backend Skeleton & `ctypes` Loader
- **Status:** Complete (starter setup)
- **Objective:** Set up FastAPI app with `/health` endpoint, config module, and `ctypes` loader stub.
- **Expected files:** `backend/app/main.py`, `backend/app/config.py`, `backend/app/bridge/engine.py`, `backend/tests/test_health.py`
- **Dependencies:** `F-02`
- **Acceptance Criteria:** `pytest` passes and `GET /health` returns HTTP 200.
- **Test Cases:** `test_health.py` checks status code 200 and JSON payload `{"status": "ok"}`.
- **Definition of Done:** `ruff check .` and `pytest` pass in CI `backend` job.

### `F-04` `[MVP]` — React Frontend Skeleton & Docker Compose
- **Status:** Complete (starter setup)
- **Objective:** Set up Vite + React + Recharts shell and Dockerfiles for reproducible dev.
- **Expected files:** `frontend/package.json`, `frontend/index.html`, `frontend/src/App.jsx`, `frontend/Dockerfile`, `backend/Dockerfile`, `docker-compose.yml`
- **Dependencies:** `F-01`
- **Acceptance Criteria:** `npm run build` succeeds without errors.
- **Test Cases:** Manual check that dev server renders starter shell.
- **Definition of Done:** CI `frontend` job passes.

---

## Phase 2: Process Creation & Lifecycle (C)

### `P-01` `[MVP]` — Process Struct & Validation Helpers
- **Objective:** Implement process creation, validation, and initialization in C.
- **Requirements:** Store PID, arrival time, CPU burst time, priority, memory requirement, remaining time, state, and timestamps (first run, completion). Reject negative arrival, zero/negative burst, duplicate PIDs, and negative memory.
- **Expected files:** `engine/include/ossim/process.h`, `engine/src/process.c`, `engine/tests/test_process.c`
- **Dependencies:** `F-02`
- **Implementation Guidance:** Keep all functions pure and deterministic; return `ossim_status_t` codes.
- **Acceptance Criteria:** Valid processes initialize in `OSSIM_STATE_NEW` with `remaining_time == burst_time`.
- **Test Cases:** Valid creation; negative arrival rejected; zero burst rejected; duplicate PID rejected.
- **Definition of Done:** All C unit tests pass with zero warnings.

### `P-02` `[MVP]` — State Machine & Valid Transitions
- **Objective:** Enforce valid transitions across `New`, `Ready`, `Running`, `Waiting`, and `Terminated`.
- **Requirements:** Allow only `NEW→READY`, `READY→RUNNING`, `RUNNING→READY`, `RUNNING→WAITING`, `WAITING→READY`, `RUNNING→TERMINATED`. Reject invalid jumps (e.g., `TERMINATED→RUNNING`, `NEW→TERMINATED`).
- **Expected files:** `engine/src/process.c`, `engine/tests/test_process.c`
- **Dependencies:** `P-01`
- **Acceptance Criteria:** Invalid transitions return `OSSIM_ERR_INVALID_STATE` without mutating state.
- **Test Cases:** Every valid edge succeeds; at least 5 invalid edges fail cleanly.
- **Definition of Done:** Transition table matches `ARCHITECTURE.md` and tests pass.

### `P-03` `[MVP]` — Deterministic Ready Queue (FIFO & Ordered Helpers)
- **Objective:** Implement reusable queue operations (push, pop, peek, remove, empty check) for scheduling algorithms.
- **Requirements:** Support dynamic growth or bounded capacity with clear error codes; no memory leaks on destroy.
- **Expected files:** `engine/include/ossim/process.h`, `engine/src/process.c`, `engine/tests/test_queue.c`
- **Dependencies:** `P-01`
- **Acceptance Criteria:** Push/pop preserves FIFO ordering; popping empty queue returns error safely.
- **Test Cases:** Empty pop; single item; wrap-around / resize stress; destroy after partial pop.
- **Definition of Done:** CTest passes with clean cleanup.

---

## Phase 3: FCFS Scheduling (C)

### `S-01` `[MVP]` — First Come First Serve (FCFS) Scheduler
- **Objective:** Implement non-preemptive FCFS scheduling.
- **Requirements:** Sort by `arrival_time` ascending, tie-break by `pid` ascending. Emit Gantt timeline slices including `IDLE` slices when CPU is idle. Record context switch count.
- **Expected files:** `engine/include/ossim/scheduler.h`, `engine/src/scheduling/fcfs.c`, `engine/tests/test_scheduler_fcfs.c`
- **Dependencies:** `P-02`, `P-03`
- **Acceptance Criteria:** Matches hand-calculated completion, waiting, turnaround, and response times.
- **Test Cases:** Standard workload; equal arrival times; idle gap between processes; single process; empty input.
- **Definition of Done:** Unit tests pass; registered in `CMakeLists.txt`.

---

## Phase 4: SJF & SRTF Scheduling (C)

### `S-02` `[MVP]` — Shortest Job First (SJF, Non-Preemptive)
- **Objective:** Implement non-preemptive SJF scheduling.
- **Requirements:** Among arrived `READY` processes, pick smallest `burst_time` (tie-break: `arrival_time`, then `pid`). Emit idle slices when no process has arrived.
- **Expected files:** `engine/src/scheduling/sjf.c`, `engine/tests/test_scheduler_sjf.c`
- **Dependencies:** `S-01`
- **Acceptance Criteria:** Matches textbook SJF examples with and without idle gaps.
- **Test Cases:** Convoy effect vs. FCFS; equal burst tie-break; late-arriving short job waits until running job finishes.
- **Definition of Done:** Unit tests pass; registered in `CMakeLists.txt`.

### `S-03` `[ADV]` — Shortest Remaining Time First (SRTF, Preemptive)
- **Objective:** Implement preemptive SRTF scheduling.
- **Requirements:** Tick-accurate or event-driven preemption when a newly arrived process has strictly shorter `remaining_time` than the running process. Merge consecutive timeline slices for the same PID.
- **Expected files:** `engine/src/scheduling/srtf.c`, `engine/tests/test_scheduler_srtf.c`
- **Dependencies:** `S-02`
- **Acceptance Criteria:** Preempts correctly, tracks context switches accurately, and never produces zero-length slices.
- **Test Cases:** Mid-burst preemption; equal remaining time (no unnecessary preemption); idle gap; all arrive at t=0.
- **Definition of Done:** Unit tests pass and match hand-worked traces.

---

## Phase 5: Priority Scheduling (C)

### `S-04` `[ADV]` — Priority Scheduling (Non-Preemptive)
- **Objective:** Implement non-preemptive priority scheduling (explicitly document lower number = higher priority).
- **Requirements:** Pick highest-priority ready process; tie-break by `arrival_time`, then `pid`.
- **Expected files:** `engine/src/scheduling/priority.c`, `engine/tests/test_scheduler_priority.c`
- **Dependencies:** `S-01`
- **Acceptance Criteria:** Respects priority ordering and tie-breakers consistently.
- **Test Cases:** Distinct priorities; equal priorities; high-priority process arriving mid-burst waits.
- **Definition of Done:** Unit tests pass.

### `S-05` `[ADV]` — Priority Scheduling (Preemptive)
- **Objective:** Extend priority scheduler with preemptive mode.
- **Requirements:** Preempt running process when a newly arrived process has strictly higher priority. Reuse timeline builder and metrics logic.
- **Expected files:** `engine/src/scheduling/priority.c`, `engine/tests/test_scheduler_priority.c`
- **Dependencies:** `S-04`
- **Acceptance Criteria:** Preempts accurately and tracks response time separately from waiting time.
- **Test Cases:** Immediate preemption on arrival; equal priority does not preempt; cascading preemptions.
- **Definition of Done:** Both modes pass all unit tests.

---

## Phase 6: Round Robin Scheduling (C)

### `S-06` `[MVP]` — Round Robin (RR) with Configurable Time Quantum
- **Objective:** Implement Round Robin scheduling with `time_quantum >= 1`.
- **Requirements:** Reject `quantum <= 0`. Handle new arrivals occurring at the exact quantum expiration tick deterministically (document order: enqueue new arrivals before re-queueing preempted process).
- **Expected files:** `engine/src/scheduling/rr.c`, `engine/tests/test_scheduler_rr.c`
- **Dependencies:** `P-03`, `S-01`
- **Acceptance Criteria:** Exact match against textbook RR traces across quantum = 1, 2, 4, and large quantum (behaves like FCFS).
- **Test Cases:** Quantum = 1; quantum > max burst; simultaneous arrival at quantum boundary; empty input; invalid quantum = 0.
- **Definition of Done:** Unit tests pass with zero warnings.

---

## Phase 7: Process Metrics, Timeline & Backend API

### `M-01` `[MVP]` — Process & Aggregate Metrics Calculator (C)
- **Objective:** Compute all scheduling metrics from process stats and Gantt timeline.
- **Requirements:** Per-process: `waiting_time`, `turnaround_time`, `response_time`, `completion_time`. Aggregate: `avg_waiting_time`, `avg_turnaround_time`, `avg_response_time`, `cpu_utilization` (0–100%), `throughput`, `context_switch_count`, `total_time`.
- **Expected files:** `engine/include/ossim/metrics.h`, `engine/src/metrics.c`, `engine/tests/test_metrics.c`
- **Dependencies:** `S-01`, `S-02`, `S-06`
- **Acceptance Criteria:** Formulas match standard OS definitions; guard against division by zero on empty workloads.
- **Test Cases:** Zero idle time (100% util); 50% idle time (50% util); single process; empty workload.
- **Definition of Done:** Unit tests pass with floating-point tolerance checks (`1e-6`).

### `M-02` `[MVP]` — C ABI Exposure & Python `ctypes` Bridge for Scheduling
- **Objective:** Expose scheduling runner functions in `ossim/api.h` / `api.c` and wrap them in `backend/app/bridge/engine.py`.
- **Requirements:** Paired `ossim_free_schedule_result()` to prevent leaks. Python wrapper always frees C memory in `finally`.
- **Expected files:** `engine/include/ossim/api.h`, `engine/src/api.c`, `backend/app/bridge/engine.py`, `backend/tests/test_bridge_scheduling.py`
- **Dependencies:** `M-01`, `S-03`, `S-05`
- **Acceptance Criteria:** Python calls all 5 schedulers (6 modes) and receives identical results to C tests.
- **Test Cases:** Bridge round-trip test for FCFS, SJF, SRTF, Priority (NP/P), RR; error propagation for invalid quantum.
- **Definition of Done:** `pytest` passes in CI.

### `M-03` `[MVP]` — FastAPI Scheduling & Comparison Endpoints
- **Objective:** Implement REST endpoints `/api/v1/scheduling/run` and `/api/v1/scheduling/compare`.
- **Requirements:** Validate requests with Pydantic v2; return Gantt slices, ready-queue snapshots (optional), per-process metrics, and aggregate metrics.
- **Expected files:** `backend/app/schemas/scheduling.py`, `backend/app/services/scheduling_service.py`, `backend/app/routes/scheduling.py`, `backend/app/main.py`, `backend/tests/test_api_scheduling.py`
- **Dependencies:** `M-02`
- **Acceptance Criteria:** Matches `docs/api-contract.md`; returns HTTP 422 on invalid input.
- **Test Cases:** Run FCFS; compare FCFS vs. SJF vs. RR on same workload; reject negative burst; reject quantum=0.
- **Definition of Done:** All backend tests pass and Swagger `/docs` renders cleanly.

---

## Phase 8: Contiguous Memory Allocation (C)

### `MEM-01` `[MVP]` — Memory Block Model, First Fit & Deallocation
- **Objective:** Implement dynamic contiguous memory pool, First Fit allocation, and deallocation with coalescing.
- **Requirements:** Track block start address, size, allocated flag, owning PID, requested size. Coalesce adjacent free blocks on free.
- **Expected files:** `engine/include/ossim/memory.h`, `engine/src/memory/allocator.c`, `engine/tests/test_memory_alloc.c`
- **Dependencies:** `F-02`
- **Acceptance Criteria:** First Fit picks lowest-address free block that fits; freeing coalesces left/right neighbors.
- **Test Cases:** Basic alloc/free; insufficient memory; coalesce left, right, and both sides; free unknown PID.
- **Definition of Done:** CTest passes with zero leaks.

### `MEM-02` `[MVP]` — Best Fit Allocation
- **Objective:** Implement Best Fit strategy selecting the smallest sufficient free block.
- **Expected files:** `engine/src/memory/allocator.c`, `engine/tests/test_memory_alloc.c`
- **Dependencies:** `MEM-01`
- **Acceptance Criteria:** Picks tightest block; tie-breaks deterministically by lowest address.
- **Test Cases:** Multiple candidate blocks; exact fit leaves no remainder block; insufficient memory.
- **Definition of Done:** Unit tests pass.

### `MEM-03` `[ADV]` — Worst Fit Allocation
- **Objective:** Implement Worst Fit strategy selecting the largest free block.
- **Expected files:** `engine/src/memory/allocator.c`, `engine/tests/test_memory_alloc.c`
- **Dependencies:** `MEM-01`
- **Acceptance Criteria:** Picks largest free block; splits remainder properly.
- **Test Cases:** Compare First vs. Best vs. Worst Fit on identical allocation sequence.
- **Definition of Done:** Unit tests pass.

---

## Phase 9: Fragmentation Calculations (C)

### `MEM-04` `[MVP]` — Internal & External Fragmentation Metrics
- **Objective:** Compute free memory, allocated memory, largest free block, internal fragmentation, and external fragmentation.
- **Requirements:** Support optional fixed-partition / rounding-unit internal fragmentation as well as variable-partition external fragmentation (`total_free - largest_free_block`, or unallocatable check for a requested size).
- **Expected files:** `engine/src/memory/allocator.c`, `engine/include/ossim/metrics.h`, `engine/tests/test_memory_frag.c`
- **Dependencies:** `MEM-01`, `MEM-02`, `MEM-03`
- **Acceptance Criteria:** Exact byte counts and ratios; `allocated + free == total_memory` invariant always holds.
- **Test Cases:** Empty pool; full pool; checkerboard free holes; post-coalesce fragmentation drops to 0.
- **Definition of Done:** Unit tests pass.

---

## Phase 10: Paging & Page Tables (C)

### `PG-01` `[MVP]` — Pages, Frames & Page Table Structure
- **Objective:** Model virtual pages, physical frames, and per-process page tables.
- **Requirements:** Configurable page size (power of 2 or positive integer), frame count, valid/present bit, frame number, reference/dirty metadata.
- **Expected files:** `engine/include/ossim/paging.h`, `engine/src/memory/paging.c`, `engine/tests/test_paging.c`
- **Dependencies:** `F-02`
- **Acceptance Criteria:** Maps pages to frames cleanly; rejects out-of-range page indices.
- **Test Cases:** Init frames; map/unmap page; query invalid page; full frame pool.
- **Definition of Done:** Unit tests pass.

### `PG-02` `[MVP]` — Logical-to-Physical Address Translation & Page Faults
- **Objective:** Translate logical addresses `(page_number, offset)` to physical addresses `frame_no * page_size + offset`.
- **Requirements:** Detect page fault when `valid == 0`. Reject addresses exceeding logical address space.
- **Expected files:** `engine/src/memory/paging.c`, `engine/tests/test_paging.c`
- **Dependencies:** `PG-01`
- **Acceptance Criteria:** Exact physical address calculation and fault detection.
- **Test Cases:** Hit translation; fault on unmapped page; boundary offset (`page_size - 1`); out-of-bounds logical address.
- **Definition of Done:** Unit tests pass.

---

## Phase 11: Page Replacement Algorithms (C)

### `PR-01` `[MVP]` — FIFO Page Replacement
- **Objective:** Implement FIFO page replacement over a reference string and frame count.
- **Requirements:** Record per-step frame contents, hit/fault status, evicted page, total faults, hit count, fault ratio.
- **Expected files:** `engine/include/ossim/replacement.h`, `engine/src/replacement/fifo.c`, `engine/tests/test_replacement_fifo.c`
- **Dependencies:** `PG-01`
- **Acceptance Criteria:** Matches classic textbook FIFO traces (including Belady's anomaly test case).
- **Test Cases:** Standard reference string; 1 frame; frames >= unique pages; Belady's anomaly (3 vs. 4 frames).
- **Definition of Done:** Unit tests pass.

### `PR-02` `[MVP]` — LRU Page Replacement
- **Objective:** Implement Least Recently Used (LRU) page replacement.
- **Requirements:** Update recency on both page hits and faults. Evict the page unused for the longest time.
- **Expected files:** `engine/src/replacement/lru.c`, `engine/tests/test_replacement_lru.c`
- **Dependencies:** `PR-01`
- **Acceptance Criteria:** Matches textbook LRU traces; fault ratio equals or beats FIFO on standard locality strings.
- **Test Cases:** Standard trace; repeated hit refreshes recency; 1 frame; empty reference string.
- **Definition of Done:** Unit tests pass.

### `PR-03` `[ADV]` — Optimal (Belady's) Page Replacement
- **Objective:** Implement Optimal page replacement looking ahead in the reference string.
- **Requirements:** Evict the page used farthest in the future (or never used again).
- **Expected files:** `engine/src/replacement/optimal.c`, `engine/tests/test_replacement_optimal.c`
- **Dependencies:** `PR-01`
- **Acceptance Criteria:** Fault count is `<=` both FIFO and LRU for every test reference string.
- **Test Cases:** Standard trace; pages never referenced again; all hits; property comparison vs. FIFO & LRU.
- **Definition of Done:** Unit tests pass.

---

## Phase 12: Memory Metrics, Bridge & Backend API

### `MEM-05` `[MVP]` — C ABI & Python Bridge for Memory & Paging
- **Objective:** Expose contiguous allocation, fragmentation, paging translation, and page replacement through `ossim/api.h` and `backend/app/bridge/engine.py`.
- **Expected files:** `engine/include/ossim/api.h`, `engine/src/api.c`, `backend/app/bridge/engine.py`, `backend/tests/test_bridge_memory.py`
- **Dependencies:** `MEM-04`, `PG-02`, `PR-03`
- **Acceptance Criteria:** All memory & replacement operations callable cleanly from Python with leak-free cleanup.
- **Test Cases:** Alloc/free trace; FIFO/LRU/Optimal comparison; address translation hit & fault.
- **Definition of Done:** `pytest` passes.

### `MEM-06` `[MVP]` — FastAPI Memory, Paging & Replacement Endpoints
- **Objective:** Implement `/api/v1/memory/*` and `/api/v1/paging/*` REST endpoints (including comparison route).
- **Expected files:** `backend/app/schemas/memory.py`, `backend/app/routes/memory.py`, `backend/app/routes/paging.py`, `backend/tests/test_api_memory.py`
- **Dependencies:** `MEM-05`
- **Acceptance Criteria:** Validates inputs via Pydantic and matches `docs/api-contract.md`.
- **Test Cases:** First/Best/Worst Fit sequence; translation hit/fault; compare FIFO/LRU/Optimal on same string.
- **Definition of Done:** Backend tests pass in CI.

---

## Phase 13: Integration of Process & Memory Modules

### `INT-01` `[ADV]` — Integrated Process + Memory Coordinator (C)
- **Objective:** Combine process admission, memory allocation, CPU scheduling, and memory release on termination.
- **Requirements:** Processes request memory before entering `READY`; insufficient memory keeps them waiting until another process terminates and frees memory; states stay synchronized at every tick.
- **Expected files:** `engine/src/integration/coordinator.c`, `engine/include/ossim/api.h`, `engine/tests/test_integration.c`
- **Dependencies:** `M-01`, `MEM-04`
- **Acceptance Criteria:** No memory leaks; allocated bytes never exceed total memory; impossible request (size > total memory) is rejected clearly.
- **Test Cases:** Memory-constrained admission delay; release triggers waiting admission; oversized process rejected.
- **Definition of Done:** CTest passes with synchronized snapshots.

### `INT-02` `[ADV]` — Integrated Simulation Backend Endpoint
- **Objective:** Expose `/api/v1/integrated/run` through the Python bridge and FastAPI.
- **Expected files:** `backend/app/schemas/integrated.py`, `backend/app/routes/integrated.py`, `backend/tests/test_api_integrated.py`
- **Dependencies:** `INT-01`, `M-03`, `MEM-06`
- **Acceptance Criteria:** Returns timeline + per-step memory map + synchronized process states + aggregate metrics.
- **Test Cases:** End-to-end integrated workload; oversized memory request returns clear error.
- **Definition of Done:** Backend tests pass in CI.

---

## Phase 14: Frontend Integration & User Experience

### `UI-01` `[MVP]` — App Layout, Navigation & API Client
- **Objective:** Build clean shell with navigation tabs (Scheduling, Memory, Paging, Integrated, Compare) and API client helpers.
- **Expected files:** `frontend/src/App.jsx`, `frontend/src/services/api.js`
- **Dependencies:** `F-04`, `M-03`
- **Acceptance Criteria:** Displays backend health status and switches cleanly between labs.
- **Definition of Done:** `npm run build` succeeds.

### `UI-02` `[MVP]` — Process Workload Editor & Interactive Gantt Chart
- **Objective:** Allow adding/editing/removing processes, picking algorithm + quantum, and viewing Gantt chart, ready queue, state transitions, and metrics cards.
- **Expected files:** `frontend/src/pages/SchedulingPage.jsx`, `frontend/src/components/ProcessForm.jsx`, `frontend/src/components/GanttChart.jsx`, `frontend/src/components/MetricsCards.jsx`
- **Dependencies:** `UI-01`
- **Acceptance Criteria:** Displays hover tooltips, idle segments, waiting/turnaround/response times, utilization, throughput, and context switches.
- **Definition of Done:** End-to-end verified against live FastAPI backend.

### `UI-03` `[MVP]` — Memory Allocation Visualizer
- **Objective:** Interactive contiguous memory bar showing allocated/free blocks, fragmentation stats, and First/Best/Worst Fit selector.
- **Expected files:** `frontend/src/pages/MemoryPage.jsx`, `frontend/src/components/MemoryBar.jsx`
- **Dependencies:** `UI-01`, `MEM-06`
- **Acceptance Criteria:** Visually differentiates allocated vs. free blocks with byte ranges and fragmentation metrics.
- **Definition of Done:** Verified with multiple alloc/free sequences.

### `UI-04` `[MVP]` — Paging, Page Table & Replacement Sequence Visualizer
- **Objective:** Interactive page table, logical→physical translator, frame grid, hit/fault badges, and fault ratio display for FIFO/LRU/Optimal.
- **Expected files:** `frontend/src/pages/PagingPage.jsx`, `frontend/src/components/PageTableView.jsx`, `frontend/src/components/ReplacementGrid.jsx`
- **Dependencies:** `UI-01`, `MEM-06`
- **Acceptance Criteria:** Step-by-step frame evolution matches backend output exactly.
- **Definition of Done:** Verified for FIFO, LRU, and Optimal.

### `UI-05` `[ADV]` — Algorithm Comparison Charts (Recharts) & Integrated Lab
- **Objective:** Side-by-side Recharts comparison charts (CPU scheduling averages & page fault ratios) plus the Integrated Simulator view with step playback slider.
- **Expected files:** `frontend/src/pages/ComparisonPage.jsx`, `frontend/src/pages/IntegratedPage.jsx`, `frontend/src/components/ComparisonChart.jsx`
- **Dependencies:** `UI-02`, `UI-03`, `UI-04`, `INT-02`
- **Acceptance Criteria:** Runs the same workload across algorithms and plots accurate comparisons.
- **Definition of Done:** `npm run build` succeeds with zero console errors.

---

## Phase 15: Testing, Validation, Benchmarking & Final Polish

### `QA-01` `[MVP]` — Cross-Layer Verification & Edge-Case Audit
- **Objective:** Verify C tests, Python bridge/API tests, and frontend builds against a matrix of edge cases (empty inputs, equal arrivals, idle gaps, single frame, Belady's anomaly, insufficient memory).
- **Dependencies:** `UI-02`, `UI-03`, `UI-04`
- **Acceptance Criteria:** Zero failing tests across CTest and pytest; all edge cases handled gracefully.
- **Definition of Done:** Edge-case matrix documented and passing.

### `QA-02` `[ADV]` — Memory Leak & Performance Check (ASan / Valgrind)
- **Objective:** Run C unit tests with AddressSanitizer/UBSan (and optionally Valgrind) and benchmark large workloads (1,000+ processes).
- **Dependencies:** `QA-01`
- **Acceptance Criteria:** Zero memory leaks, zero undefined behavior reports.
- **Definition of Done:** Clean sanitizer CI run recorded.

### `QA-03` `[ADV]` — Documentation Polish, Docker End-to-End & Demo Presets
- **Objective:** Add preset workloads in the UI, verify `docker compose up --build` from clean clone, and finalize README screenshots/GIFs.
- **Dependencies:** `UI-05`, `QA-01`
- **Acceptance Criteria:** Fresh user can run the full simulator with one Docker command.
- **Definition of Done:** Tagged release `v1.0.0` with green CI.
