#ifndef OSSIM_TYPES_H
#define OSSIM_TYPES_H

/*
 * Core data types shared by every engine module.
 * Rules: plain structs and fixed-size integers only (CFFI-friendly),
 * no pointers owned by the engine, caller allocates all buffers.
 */

#include <stdint.h>

typedef enum {
    OSSIM_STATE_NEW = 0,
    OSSIM_STATE_READY = 1,
    OSSIM_STATE_RUNNING = 2,
    OSSIM_STATE_WAITING = 3,
    OSSIM_STATE_TERMINATED = 4
} ossim_state_t;

/* Input description of one process. */
typedef struct {
    int32_t pid;
    int32_t arrival_time;
    int32_t burst_time;
    int32_t priority;     /* lower number = higher priority */
    int32_t memory_size;  /* in KB, used by memory module */
} ossim_process_t;

/* One contiguous slice of CPU time. pid == -1 means CPU idle. */
typedef struct {
    int32_t pid;
    int32_t start;
    int32_t end;
} ossim_gantt_segment_t;

/* Per-process result metrics. */
typedef struct {
    int32_t pid;
    int32_t completion_time;
    int32_t turnaround_time;
    int32_t waiting_time;
    int32_t response_time;
} ossim_process_metrics_t;

/* Aggregate result metrics for a whole run. */
typedef struct {
    double avg_waiting_time;
    double avg_turnaround_time;
    double avg_response_time;
    double cpu_utilization;  /* 0.0 - 100.0 */
    double throughput;       /* processes per time unit */
    int32_t context_switches;
    int32_t total_time;
} ossim_summary_metrics_t;

#endif /* OSSIM_TYPES_H */
