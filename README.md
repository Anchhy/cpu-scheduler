# CPU Scheduling Algorithm Simulator

## Features
- Algorithms:
  - FCFS (First Come First Serve)
  - SJF (Non-preemptive)
  - SRT (Preemptive)
  - RR (Round Robin)
  - MLFQ (3 queues, RR/RR/FCFS + Aging)
- Input:
  - CLI: PID:Arrival:Burst (priority optional)
  - File: JSON or CSV
- Output:
  - ASCII Gantt Chart
  - Per-process metrics: Waiting Time, Turnaround Time, Response Time
  - Average metrics
- Optional export results to CSV/JSON

---

## Setup
Requires Python 3.8+.

Run:
```bash
python3 scheduler.py --help
