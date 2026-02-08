## **Assignment: Operating Systems**  
### **GROUP: I4-GIC-C**

</div>

---

| Name of Students | ID of Students | Score |
| --- | --- | --- |
| Ang Panha | e20221707 | .......... |
| Et Anchhy | e20220608 | .......... |
| Chi Sav Moeng | e20220753 | .......... |
| Chhon Pheakdey | e20221063 | .......... |
| Chhum Panha | e20220815 | .......... |

**Lecturer:** Mr. HENG RATHPISEY

**Academic year 2025-2026**
<br>

**Lecturer:**  
**Mr. HENG RATHPISEY**

<br><br><br><br><br><br><br><br><br><br>

<div align="center">

### **Academic year 2025–2026**

</div>

## **1. Introduction**
In an operating system, the Central Processing Unit (CPU) is one of the most important resources because it executes all active processes. Since multiple processes may compete for CPU time at the same moment, the operating system must decide which process should be executed first and how long it should be allowed to run. This decision-making mechanism is known as CPU scheduling.

CPU scheduling plays a crucial role in determining overall system performance, responsiveness, and fairness. An efficient scheduling algorithm can significantly reduce waiting time, improve response time for users, and prevent certain processes from being starved of CPU resources. Different scheduling algorithms are designed with different objectives in mind, such as minimizing average waiting time, maximizing CPU utilization, ensuring fairness among processes, and improving system responsiveness.

This project focuses on the implementation and simulation of several widely used CPU scheduling algorithms. By simulating process execution and visualizing the scheduling behavior using Gantt charts, the project provides a practical understanding of how each algorithm operates. In addition, key performance metrics such as Waiting Time, Turnaround Time, and Response Time are calculated and compared to analyze the strengths and weaknesses of each scheduling strategy.

**which process runs next** and **for how long**.

Different scheduling algorithms have different goals, such as:

* Minimizing waiting time
* Improving system responsiveness
* Preventing starvation
* Balancing fairness and efficiency

This project implements and compares several common CPU scheduling algorithms through simulation.

---

## **2. Project Objectives**

The objectives of this project are:

1. To understand how CPU scheduling works in an operating system.
2. To implement major CPU scheduling algorithms:

   * First Come First Serve (FCFS)
   * Shortest Job First (SJF)
   * Shortest Remaining Time (SRT)
   * Round Robin (RR)
   * Multilevel Feedback Queue (MLFQ)
3. To simulate process execution over time.
4. To visualize execution using a **Gantt chart**.
5. To calculate and compare:

   * Waiting Time
   * Turnaround Time
   * Response Time
6. To analyze the performance of each scheduling algorithm.

---

## **3. System Overview**

The simulator is a **console-based application** written in Python.
It accepts user-defined processes and applies a selected scheduling algorithm to simulate CPU execution.

### **Inputs**

* Process ID
* Arrival Time
* Burst Time
* (Optional) Priority (for MLFQ)

### **Outputs**

* Gantt Chart (ASCII-based)
* Per-process metrics:

  * Waiting Time
  * Turnaround Time
  * Response Time
* Average values of all metrics

---

## **4. Scheduling Algorithms Implemented**

### **4.1 First Come First Serve (FCFS)**

FCFS schedules processes in the order they arrive.

**Characteristics:**

* Non-preemptive
* Simple to implement
* Can cause long waiting times (convoy effect)

**Advantages:**

* Easy and fair in arrival order

**Disadvantages:**

* Poor performance when long jobs arrive early

---

### **4.2 Shortest Job First (SJF – Non-preemptive)**

SJF selects the process with the shortest burst time among ready processes.

**Characteristics:**

* Non-preemptive
* Requires knowledge of burst time

**Advantages:**

* Minimizes average waiting time

**Disadvantages:**

* Starvation of long processes is possible

---

### **4.3 Shortest Remaining Time (SRT – Preemptive)**

SRT is the preemptive version of SJF.
The running process can be interrupted if a shorter job arrives.

**Characteristics:**

* Preemptive
* Dynamic decision-making

**Advantages:**

* Excellent average waiting time

**Disadvantages:**

* High overhead due to frequent context switches

---

### **4.4 Round Robin (RR)**

Round Robin assigns a fixed time quantum to each process.

**Characteristics:**

* Preemptive
* Time-sharing system
* Fair to all processes

**Advantages:**

* Good response time
* No starvation

**Disadvantages:**

* Performance depends on quantum size

---

### **4.5 Multilevel Feedback Queue (MLFQ)**

MLFQ uses multiple queues with different priorities and scheduling rules.

**Configuration Used:**

* Queue 0: Round Robin (Quantum = 2)
* Queue 1: Round Robin (Quantum = 4)
* Queue 2: FCFS
* Aging enabled to prevent starvation

**Advantages:**

* Adaptive to process behavior
* Prevents starvation
* Suitable for real systems

**Disadvantages:**

* Complex to implement
* Harder to tune parameters

---

## **5. Performance Metrics**

The following metrics are used:

### **5.1 Turnaround Time (TAT)**

```
TAT = Finish Time − Arrival Time
```

### **5.2 Waiting Time (WT)**

```
WT = Turnaround Time − Burst Time
```

### **5.3 Response Time (RT)**

```
RT = First CPU Start Time − Arrival Time
```

Average values are calculated for comparison.

---

## **6. Sample Scenario**

### **Process Set**

| Process | Arrival Time | Burst Time |
| ------- | ------------ | ---------- |
| P1      | 0            | 5          |
| P2      | 1            | 3          |
| P3      | 2            | 8          |
| P4      | 3            | 6          |

**Round Robin Quantum:** 2
**MLFQ Queues:** [2, 4, FCFS]

---

## **7. Simulation Output**

### **7.1 Gantt Chart**

The simulator displays an ASCII-based Gantt chart showing:

* Execution order of processes
* CPU idle periods
* Preemptions and time slices

Example:

```
+----+----+----+----+
| P1 | P2 | P1 | P3 |
+----+----+----+----+
0    2    4    6    8
```

---

### **7.2 Metrics Table**

The simulator generates a table showing:

* Start time
* Finish time
* Waiting time
* Turnaround time
* Response time

Average metrics are also displayed at the bottom.

---

## **8. Performance Comparison**

| Algorithm | Avg WT   | Avg TAT  | Avg RT   |
| --------- | -------- | -------- | -------- |
| FCFS      | High     | High     | Medium   |
| SJF       | Low      | Low      | Medium   |
| SRT       | Very Low | Low      | Low      |
| RR        | Medium   | Medium   | Very Low |
| MLFQ      | Balanced | Balanced | Low      |

**Observation:**

* SJF/SRT perform best in minimizing waiting time.
* RR provides the best response time.
* MLFQ offers the best overall balance and fairness.


## Input/Ouput
🔹1. FCFS
``` python scheduler.py --algo fcfs --process P1:0:5 P2:1:3 P3:2:8 P4:3:6 ```
![](FCFS.png)

🔹 2. SJF (Non-preemptive)
``` python scheduler.py --algo sjf --process P1:0:5 P2:1:3 P3:2:8 P4:3:6```
![](SJF.png)

🔹 3. SRT (Preemptive)
```python scheduler.py --algo srt --process P1:0:5 P2:1:3 P3:2:8 P4:3:6``
![](SRT.png)

🔹 4. Round Robin (Quantum = 2)
```python scheduler.py --algo rr --quantum 2 --process P1:0:5 P2:1:3 P3:2:8 P4:3:6```
![](RR.png)

🔹 5. MLFQ (your project requirement)
```python scheduler.py --algo mlfq --quantum 2 --mlfq_q1 4 --aging 8 --process P1:0:5 P2:1:3 P3:2:8 P4:3:6```
![](MLFQ.png)

---

## **9. Challenges Faced**

1. Handling preemption correctly in SRT and MLFQ
2. Tracking first response time accurately
3. Implementing aging to prevent starvation
4. Managing multiple queues in MLFQ
5. Visualizing execution in text-based Gantt charts

---

## **10. Conclusion**

This project successfully demonstrates how different CPU scheduling algorithms affect system performance.

Key conclusions:

* No single algorithm is best for all cases
* Preemptive algorithms improve responsiveness
* MLFQ is the most practical and flexible scheduler
* Proper scheduling improves system efficiency and user experience

The simulator provides a clear and practical way to understand CPU scheduling concepts in operating systems.

---

## **11. Future Improvements**

* GUI-based visualization
* Graphical Gantt chart using matplotlib
* Support for priority scheduling
* Automatic performance comparison charts
* Real-time simulation speed control

---

## **12. References**

1. Silberschatz, A., Galvin, P. B., & Gagne, G.
   *Operating System Concepts*, Wiley
2. Tanenbaum, A. S.
   *Modern Operating Systems*
3. Linux Kernel Scheduling Documentation

