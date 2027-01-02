# API & C ABI Contract (Planned)

This document defines the planned REST endpoints (FastAPI) and the corresponding C ABI responsibilities (`engine/include/ossim/api.h`). Endpoints will be implemented phase by phase per [TASK.md](../TASK.md).

---

## 1. Health (Implemented in Starter)

| Method | Path | Response |
|---|---|---|
| `GET` | `/health` | `{"status": "ok", "engine_version": "0.1.0"}` |

---

## 2. Process & CPU Scheduling (`/api/v1/scheduling`)

### `POST /api/v1/scheduling/run`
Request:
```json
{
  "algorithm": "rr",
  "time_quantum": 2,
  "processes": [
    { "pid": 1, "arrival_time": 0, "burst_time": 5, "priority": 2, "memory_required": 128 },
    { "pid": 2, "arrival_time": 1, "burst_time": 3, "priority": 1, "memory_required": 64 }
  ]
}
```
Supported `algorithm` values: `fcfs`, `sjf`, `srtf`, `priority_np`, `priority_p`, `rr`.

Response:
```json
{
  "algorithm": "rr",
  "timeline": [
    { "pid": 1, "start": 0, "end": 2, "is_idle": false },
    { "pid": 2, "start": 2, "end": 4, "is_idle": false }
  ],
  "processes": [
    { "pid": 1, "completion_time": 8, "waiting_time": 3, "turnaround_time": 8, "response_time": 0 }
  ],
  "metrics": {
    "avg_waiting_time": 2.5,
    "avg_turnaround_time": 6.5,
    "avg_response_time": 0.5,
    "cpu_utilization": 100.0,
    "throughput": 0.25,
    "context_switch_count": 3,
    "total_time": 8
  }
}
```

### `POST /api/v1/scheduling/compare`
Accepts `{ "processes": [...], "algorithms": ["fcfs", "sjf", "rr"], "time_quantum": 2 }` and returns an array of results matching `/run`.

---

## 3. Contiguous Memory Allocation (`/api/v1/memory`)

### `POST /api/v1/memory/simulate`
Request:
```json
{
  "total_memory": 1024,
  "strategy": "first_fit",
  "operations": [
    { "op": "alloc", "pid": 1, "size": 256 },
    { "op": "alloc", "pid": 2, "size": 128 },
    { "op": "free", "pid": 1 }
  ]
}
```
Supported `strategy` values: `first_fit`, `best_fit`, `worst_fit`.

Returns step-by-step block snapshots (`start`, `size`, `allocated`, `pid`), failed requests, allocated/free totals, largest free block, internal fragmentation, and external fragmentation.

---

## 4. Paging & Page Replacement (`/api/v1/paging`)

### `POST /api/v1/paging/translate`
Translates a logical address `(page_number, offset)` using a supplied page table and `page_size`, returning `physical_address` or `page_fault: true`.

### `POST /api/v1/paging/replace`
Request:
```json
{
  "algorithm": "lru",
  "frame_count": 3,
  "reference_string": [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2]
}
```
Supported `algorithm` values: `fifo`, `lru`, `optimal`.

Returns `steps` (frames snapshot, `hit`, `evicted_page`), `page_faults`, `page_hits`, and `page_fault_ratio`.

### `POST /api/v1/paging/compare`
Runs FIFO, LRU, and Optimal on the same `reference_string` and `frame_count`.

---

## 5. Integrated Simulation (`/api/v1/integrated`)

### `POST /api/v1/integrated/run`
Accepts `processes`, `total_memory`, `memory_strategy`, `scheduling_algorithm`, and optional `time_quantum`. Returns synchronized timeline slices, memory block snapshots per event, process state transitions, and aggregate metrics.

---

## 6. C ABI Conventions (`engine/include/ossim/api.h`)

- All exported symbols are prefixed with `ossim_` and annotated with `OSSIM_API`.
- All functions return `ossim_status_t` (`OSSIM_OK == 0`, negative on error).
- Any heap buffer returned by C must be released via a paired `ossim_free_*` function.
