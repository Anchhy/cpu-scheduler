#!/usr/bin/env python3
from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional, Any
import json, csv, argparse, sys
from collections import deque

# -----------------------------
# Data Models
# -----------------------------
@dataclass
class Process:
    pid: str
    arrival: int
    burst: int
    priority: int = 0  # optional, used if you want later
    # runtime fields
    remaining: int = field(init=False)
    start_time: Optional[int] = field(default=None, init=False)
    finish_time: Optional[int] = field(default=None, init=False)
    response_time: Optional[int] = field(default=None, init=False)

    def __post_init__(self):
        if self.arrival < 0 or self.burst <= 0:
            raise ValueError("Arrival must be >= 0 and Burst must be > 0")
        self.remaining = self.burst


@dataclass
class Segment:
    pid: str   # process id or "IDLE"
    start: int
    end: int


# -----------------------------
# Helpers: IO
# -----------------------------
def load_processes_from_json(path: str) -> List[Process]:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    procs = []
    for item in data:
        procs.append(Process(
            pid=str(item["pid"]),
            arrival=int(item["arrival"]),
            burst=int(item["burst"]),
            priority=int(item.get("priority", 0)),
        ))
    return procs


def load_processes_from_csv(path: str) -> List[Process]:
    procs = []
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            procs.append(Process(
                pid=str(row["pid"]),
                arrival=int(row["arrival"]),
                burst=int(row["burst"]),
                priority=int(row.get("priority", 0) or 0),
            ))
    return procs


def parse_processes_from_cli(raw: List[str]) -> List[Process]:
    """
    Format: PID:ARRIVAL:BURST  (priority optional as PID:ARRIVAL:BURST:PRIORITY)
    Example: P1:0:5 P2:1:3 P3:2:8 P4:3:6
    """
    procs = []
    for token in raw:
        parts = token.split(":")
        if len(parts) not in (3, 4):
            raise ValueError(f"Bad process format: {token}")
        pid, a, b = parts[0], int(parts[1]), int(parts[2])
        pr = int(parts[3]) if len(parts) == 4 else 0
        procs.append(Process(pid=pid, arrival=a, burst=b, priority=pr))
    return procs


def deep_copy_processes(procs: List[Process]) -> List[Process]:
    # recreate fresh runtime fields
    return [Process(p.pid, p.arrival, p.burst, p.priority) for p in procs]


# -----------------------------
# Helpers: Gantt + Metrics
# -----------------------------
def merge_segments(segments: List[Segment]) -> List[Segment]:
    if not segments:
        return []
    merged = [segments[0]]
    for s in segments[1:]:
        last = merged[-1]
        if s.pid == last.pid and s.start == last.end:
            last.end = s.end
        else:
            merged.append(s)
    return merged


def render_gantt(segments: List[Segment]) -> str:
    segments = merge_segments(segments)
    if not segments:
        return "(no schedule)"
    # Top bar
    bar = ""
    labels = ""
    times = ""
    for s in segments:
        width = max(1, s.end - s.start)  # at least 1
        bar += "+" + "-" * (width * 2)
        label = f"{s.pid}"
        label = label[: width * 2].center(width * 2)
        labels += "|" + label
    bar += "+"

    # times line
    # show start times under bars
    times_list = [segments[0].start] + [s.end for s in segments]
    # build times spaced roughly proportional
    times = str(times_list[0])
    cursor = 0
    for i, s in enumerate(segments):
        width = max(1, s.end - s.start) * 2 + 1  # + for separator
        cursor += width
        t = str(times_list[i + 1])
        times += " " * max(1, cursor - len(times)) + t

    return "\n".join([bar, labels + "|", bar, times])


def compute_metrics(procs: List[Process]) -> Dict[str, Dict[str, int]]:
    """
    waiting = turnaround - burst
    turnaround = finish - arrival
    response = first_start - arrival
    """
    out: Dict[str, Dict[str, int]] = {}
    for p in procs:
        if p.finish_time is None or p.start_time is None or p.response_time is None:
            raise RuntimeError(f"Process {p.pid} missing times.")
        turnaround = p.finish_time - p.arrival
        waiting = turnaround - p.burst
        response = p.response_time
        out[p.pid] = {
            "arrival": p.arrival,
            "burst": p.burst,
            "start": p.start_time,
            "finish": p.finish_time,
            "waiting": waiting,
            "turnaround": turnaround,
            "response": response,
        }
    return out


def print_metrics_table(metrics: Dict[str, Dict[str, int]]) -> None:
    pids = sorted(metrics.keys(), key=lambda x: (x.strip("Pp").isdigit() is False, x))
    headers = ["PID", "AT", "BT", "ST", "FT", "WT", "TAT", "RT"]
    rows = []
    for pid in pids:
        m = metrics[pid]
        rows.append([pid, m["arrival"], m["burst"], m["start"], m["finish"],
                     m["waiting"], m["turnaround"], m["response"]])

    # compute averages
    n = len(rows)
    avg_wt = sum(r[5] for r in rows) / n
    avg_tat = sum(r[6] for r in rows) / n
    avg_rt = sum(r[7] for r in rows) / n

    # print
    colw = [max(len(str(x)) for x in col) for col in zip(headers, *rows)]
    fmt = "  ".join("{:<" + str(w) + "}" for w in colw)
    print(fmt.format(*headers))
    print(fmt.format(*["-" * w for w in colw]))
    for r in rows:
        print(fmt.format(*r))
    print()
    print(f"Averages: WT={avg_wt:.2f}, TAT={avg_tat:.2f}, RT={avg_rt:.2f}")


def export_results(metrics: Dict[str, Dict[str, int]], path: str) -> None:
    if path.lower().endswith(".json"):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(metrics, f, indent=2)
    elif path.lower().endswith(".csv"):
        with open(path, "w", newline="", encoding="utf-8") as f:
            fieldnames = ["pid", "arrival", "burst", "start", "finish", "waiting", "turnaround", "response"]
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for pid, m in metrics.items():
                writer.writerow({
                    "pid": pid,
                    "arrival": m["arrival"],
                    "burst": m["burst"],
                    "start": m["start"],
                    "finish": m["finish"],
                    "waiting": m["waiting"],
                    "turnaround": m["turnaround"],
                    "response": m["response"],
                })
    else:
        raise ValueError("Export path must end with .json or .csv")


# -----------------------------
# Scheduling Algorithms
# -----------------------------
def _mark_first_response(p: Process, t: int) -> None:
    if p.response_time is None:
        p.response_time = t - p.arrival
    if p.start_time is None:
        p.start_time = t


def schedule_fcfs(procs_in: List[Process]) -> Tuple[List[Segment], List[Process]]:
    procs = deep_copy_processes(procs_in)
    procs.sort(key=lambda p: (p.arrival, p.pid))
    t = 0
    segs: List[Segment] = []
    for p in procs:
        if t < p.arrival:
            segs.append(Segment("IDLE", t, p.arrival))
            t = p.arrival
        _mark_first_response(p, t)
        segs.append(Segment(p.pid, t, t + p.burst))
        t += p.burst
        p.remaining = 0
        p.finish_time = t
    return merge_segments(segs), procs


def schedule_sjf_nonpreemptive(procs_in: List[Process]) -> Tuple[List[Segment], List[Process]]:
    procs = deep_copy_processes(procs_in)
    t = 0
    segs: List[Segment] = []
    done = set()
    n = len(procs)

    while len(done) < n:
        ready = [p for p in procs if p.pid not in done and p.arrival <= t]
        if not ready:
            # jump to next arrival
            next_arr = min(p.arrival for p in procs if p.pid not in done)
            if t < next_arr:
                segs.append(Segment("IDLE", t, next_arr))
            t = next_arr
            continue

        # pick shortest burst
        ready.sort(key=lambda p: (p.burst, p.arrival, p.pid))
        p = ready[0]
        _mark_first_response(p, t)
        segs.append(Segment(p.pid, t, t + p.burst))
        t += p.burst
        p.remaining = 0
        p.finish_time = t
        done.add(p.pid)

    return merge_segments(segs), procs


def schedule_srt_preemptive(procs_in: List[Process]) -> Tuple[List[Segment], List[Process]]:
    procs = deep_copy_processes(procs_in)
    t = 0
    segs: List[Segment] = []
    n = len(procs)
    finished = 0
    current: Optional[Process] = None

    while finished < n:
        ready = [p for p in procs if p.remaining > 0 and p.arrival <= t]
        if not ready:
            # no one ready: jump to next arrival
            next_arr = min(p.arrival for p in procs if p.remaining > 0)
            if t < next_arr:
                segs.append(Segment("IDLE", t, next_arr))
            t = next_arr
            continue

        ready.sort(key=lambda p: (p.remaining, p.arrival, p.pid))
        pick = ready[0]

        # run 1 time unit (preemptive each tick)
        if current is None or current.pid != pick.pid:
            current = pick

        _mark_first_response(pick, t)
        segs.append(Segment(pick.pid, t, t + 1))
        pick.remaining -= 1
        t += 1
        if pick.remaining == 0:
            pick.finish_time = t
            finished += 1

    return merge_segments(segs), procs


def schedule_rr(procs_in: List[Process], quantum: int) -> Tuple[List[Segment], List[Process]]:
    if quantum <= 0:
        raise ValueError("Quantum must be > 0")
    procs = deep_copy_processes(procs_in)
    procs.sort(key=lambda p: (p.arrival, p.pid))
    t = 0
    segs: List[Segment] = []

    q = deque()
    i = 0  # index into sorted list

    def push_arrivals(now: int):
        nonlocal i
        while i < len(procs) and procs[i].arrival <= now:
            q.append(procs[i])
            i += 1

    push_arrivals(t)

    while True:
        if not q:
            # if all finished -> stop
            remaining_any = any(p.remaining > 0 for p in procs)
            if not remaining_any:
                break
            # jump to next arrival
            next_arr = min(p.arrival for p in procs if p.remaining > 0 and p.arrival > t)
            if t < next_arr:
                segs.append(Segment("IDLE", t, next_arr))
            t = next_arr
            push_arrivals(t)
            continue

        p = q.popleft()
        if p.remaining <= 0:
            continue

        _mark_first_response(p, t)
        run = min(quantum, p.remaining)
        segs.append(Segment(p.pid, t, t + run))
        # during run, new arrivals can appear; we add after advancing time
        start = t
        t += run
        p.remaining -= run
        # add arrivals that came while running
        push_arrivals(t)

        if p.remaining > 0:
            q.append(p)
        else:
            p.finish_time = t

    return merge_segments(segs), procs


def schedule_mlfq(
    procs_in: List[Process],
    quanta: List[Optional[int]],   # [q0, q1, None for FCFS]
    aging_threshold: int = 8       # time units waiting before promotion
) -> Tuple[List[Segment], List[Process]]:
    """
    3-level MLFQ typical:
      Q0: RR quantum quanta[0]
      Q1: RR quantum quanta[1]
      Q2: FCFS (quanta[2] = None)
    Demotion: if process uses full quantum in a queue and still not finished -> go down one level
    Promotion (aging): if waiting too long in lower queues -> move up.
    """
    if len(quanta) != 3:
        raise ValueError("MLFQ expects exactly 3 queues (quanta length 3).")
    if quanta[0] is None or quanta[1] is None:
        raise ValueError("Queue 0 and 1 must have RR quanta (ints).")

    procs = deep_copy_processes(procs_in)
    procs.sort(key=lambda p: (p.arrival, p.pid))
    t = 0
    segs: List[Segment] = []

    Q0, Q1, Q2 = deque(), deque(), deque()
    i = 0

    # track waiting time in queues for aging
    last_enqueued_time: Dict[str, int] = {}

    def enqueue(level: int, p: Process, now: int):
        if level == 0:
            Q0.append(p)
        elif level == 1:
            Q1.append(p)
        else:
            Q2.append(p)
        last_enqueued_time[p.pid] = now

    def push_arrivals(now: int):
        nonlocal i
        while i < len(procs) and procs[i].arrival <= now:
            enqueue(0, procs[i], now)
            i += 1

    def apply_aging(now: int):
        # promote from Q2->Q1 and Q1->Q0 if waited too long
        def promote(src: deque, dst_level: int):
            kept = deque()
            while src:
                p = src.popleft()
                waited = now - last_enqueued_time.get(p.pid, now)
                if waited >= aging_threshold and p.remaining > 0:
                    enqueue(dst_level, p, now)
                else:
                    kept.append(p)
            src.extend(kept)

        promote(Q2, 1)
        promote(Q1, 0)

    push_arrivals(t)

    def any_remaining() -> bool:
        return any(p.remaining > 0 for p in procs)

    while any_remaining():
        push_arrivals(t)
        apply_aging(t)

        # pick from highest priority non-empty queue
        if Q0:
            p = Q0.popleft()
            _mark_first_response(p, t)
            q = int(quanta[0])
            run = min(q, p.remaining)
            segs.append(Segment(p.pid, t, t + run))
            t += run
            p.remaining -= run
            push_arrivals(t)
            apply_aging(t)
            if p.remaining > 0:
                # demote if used full quantum
                if run == q:
                    enqueue(1, p, t)
                else:
                    enqueue(0, p, t)
            else:
                p.finish_time = t

        elif Q1:
            p = Q1.popleft()
            _mark_first_response(p, t)
            q = int(quanta[1])
            run = min(q, p.remaining)
            segs.append(Segment(p.pid, t, t + run))
            t += run
            p.remaining -= run
            push_arrivals(t)
            apply_aging(t)
            if p.remaining > 0:
                if run == q:
                    enqueue(2, p, t)
                else:
                    enqueue(1, p, t)
            else:
                p.finish_time = t

        elif Q2:
            # FCFS: run until finish, but still allow new arrivals to go to Q0 (preempt? typical MLFQ is preemptive by higher queues)
            p = Q2.popleft()
            _mark_first_response(p, t)

            # Run 1 unit at a time so higher queues can preempt
            segs.append(Segment(p.pid, t, t + 1))
            p.remaining -= 1
            t += 1
            push_arrivals(t)
            apply_aging(t)

            if p.remaining > 0:
                # If higher queues have something, preempt and re-enqueue to Q2 (FCFS order approximate)
                if Q0 or Q1:
                    enqueue(2, p, t)
                else:
                    # continue running by putting back to front-ish (to approximate FCFS, we requeue at left)
                    Q2.appendleft(p)
                    last_enqueued_time[p.pid] = t  # keep as "active", not aging while running
            else:
                p.finish_time = t

        else:
            # no one ready: jump to next arrival
            next_arrivals = [p.arrival for p in procs if p.remaining > 0 and p.arrival > t]
            if not next_arrivals:
                break
            nxt = min(next_arrivals)
            if t < nxt:
                segs.append(Segment("IDLE", t, nxt))
            t = nxt
            push_arrivals(t)

    return merge_segments(segs), procs


# -----------------------------
# CLI Runner
# -----------------------------
def main():
    parser = argparse.ArgumentParser(description="CPU Scheduling Algorithm Simulator")
    parser.add_argument("--algo", required=True,
                        choices=["fcfs", "sjf", "srt", "rr", "mlfq"],
                        help="Scheduling algorithm")
    parser.add_argument("--process", nargs="*", default=None,
                        help="Processes as PID:AT:BT or PID:AT:BT:PRIO (example: P1:0:5 P2:1:3)")
    parser.add_argument("--file", default=None, help="Load processes from JSON/CSV file")
    parser.add_argument("--quantum", type=int, default=2, help="Quantum for RR (and MLFQ q0)")
    parser.add_argument("--mlfq_q1", type=int, default=4, help="Quantum for MLFQ queue1")
    parser.add_argument("--aging", type=int, default=8, help="Aging threshold (time units) for MLFQ")
    parser.add_argument("--export", default=None, help="Export metrics to .json or .csv")

    args = parser.parse_args()

    if args.file:
        if args.file.lower().endswith(".json"):
            procs = load_processes_from_json(args.file)
        elif args.file.lower().endswith(".csv"):
            procs = load_processes_from_csv(args.file)
        else:
            print("File must be .json or .csv", file=sys.stderr)
            sys.exit(1)
    elif args.process:
        procs = parse_processes_from_cli(args.process)
    else:
        print("Provide --file or --process", file=sys.stderr)
        sys.exit(1)

    # run algo
    if args.algo == "fcfs":
        segs, done = schedule_fcfs(procs)
    elif args.algo == "sjf":
        segs, done = schedule_sjf_nonpreemptive(procs)
    elif args.algo == "srt":
        segs, done = schedule_srt_preemptive(procs)
    elif args.algo == "rr":
        segs, done = schedule_rr(procs, quantum=args.quantum)
    else:
        segs, done = schedule_mlfq(
            procs,
            quanta=[args.quantum, args.mlfq_q1, None],
            aging_threshold=args.aging
        )

    print("\n=== GANTT CHART ===")
    print(render_gantt(segs))

    metrics = compute_metrics(done)
    print("\n=== METRICS ===")
    print_metrics_table(metrics)

    if args.export:
        export_results(metrics, args.export)
        print(f"\nExported results to: {args.export}")


if __name__ == "__main__":
    main()
