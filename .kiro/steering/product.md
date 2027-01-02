# Product Steering — Interactive OS Process & Memory Management Simulator

## Purpose
Build an interactive web application that simulates operating system **process management**, **CPU scheduling**, **contiguous memory allocation**, **paging / virtual memory**, and **page replacement** — strictly as a deterministic simulation.

## Hard Constraints
- **Simulation only:** Never spawn, schedule, or manage real OS processes or allocate virtual OS page tables as real kernel resources.
- **Independent modules first:** Process Management and Memory Management must work standalone before connecting through the Integration Coordinator.
- **Mathematically correct & deterministic:** Identical inputs must always produce identical outputs with documented tie-breaking rules (ascending `pid` by default).
- **One task at a time:** Implement tasks in dependency order from `TASK.md`. Do not skip ahead or mix unrelated tasks in a single PR.

## Core Modules
1. Process lifecycle & CPU scheduling (FCFS, SJF, SRTF, Priority NP/P, Round Robin).
2. Contiguous memory allocation (First Fit, Best Fit, Worst Fit) & fragmentation.
3. Paging, page tables, address translation & page replacement (FIFO, LRU, Optimal).
4. Performance metrics & side-by-side algorithm comparisons.
5. Modular process + memory integration (Phase 13).
