# Mobile Edge Computing: Task-Offloading Latency-Energy Trade-off Simulator

A Monte Carlo simulation framework in Python evaluating latency, energy consumption, and deadline-violation trade-offs across Local, Edge, and Cloud task-offloading policies in a 5G New Radio (5G NR) environment.

**Course:** COE 446 – Mobile Computing (Term 261)  
**Institution:** King Fahd University of Petroleum and Minerals (KFUPM)  
**Instructor:** Dr. Zeeshan Kaleem  
**Team Members:**  
- **Baylasan Arab** (`202247600`)  
- **Fatimah Abushomi** (`202252360`)  

---

## 1. Overview & Problem Statement
Mobile devices running compute-intensive, delay-sensitive applications (e.g., AR/VR, real-time analytics, and sensor fusion) face a trade-off between **battery longevity** and **task completion latency**. Executing tasks locally avoids wireless transmission overhead but drains device energy and risks missing strict deadlines on constrained mobile CPUs. Offloading accelerates computation on remote servers at the cost of wireless uplink energy and network propagation delays.

For every arriving task, the simulator evaluates three execution targets—**Local CPU**, **Edge Server**, and **Cloud Server**—and compares four offloading policies across varying channel conditions, battery levels, and latency constraints.

---

## 2. System Models (`config.py`, `models.py`)
Each task is characterized by input size $D$ (bits), computational intensity $C$ (CPU cycles/bit), wireless Signal-to-Noise Ratio $\text{SNR}$ (dB), remaining battery level $B \in [5\%, 100\%]$, and maximum deadline $\tau_{\max}$ (s).

* **Wireless Uplink & Downlink (`models.py`):** Achievable uplink data rate follows capped Shannon–Hartley capacity over a 5G NR allocation ($5\text{ RBs} \times 12\text{ subcarriers} \times 30\text{ kHz} \Rightarrow B_w = 1.8\text{ MHz}$) with maximum spectral efficiency $\eta_{\max} = 6.0\text{ bits/s/Hz}$ and implementation efficiency $\eta = 0.75$:
  $$R = \eta \cdot B_w \min\!\left(\log_2(1 + \text{SNR}),\, \eta_{\max}\right)$$
  Uplink transmission time is $T_{\text{tx}} = D / R$, downlink reception time is $T_{\text{rx}} = (0.05 D) / (2 R)$, and mobile offloading energy accounts for active transmission ($P_{\text{tx}} = 1.0\text{ W}$), server-wait idle power ($P_{\text{idle}} = 0.05\text{ W}$), reception ($P_{\text{rx}} = 0.3\text{ W}$), and radio tail energy ($E_{\text{tail}} = 0.15\text{ J}$):
  $$E_{\text{offload}} = P_{\text{tx}} T_{\text{tx}} + P_{\text{idle}}(T_{\text{prop}} + T_{\text{proc}}) + P_{\text{rx}} T_{\text{rx}} + E_{\text{tail}}$$
* **Execution Targets (`config.py`, `models.py`):**
  * **Local CPU ($f_{\text{local}} = 1.0\text{ GHz}$):** Zero network delay; dynamic CMOS energy $E_{\text{local}} = \kappa f_{\text{local}}^2 (D \cdot C)$ with $\kappa = 10^{-27}$.
  * **Edge Server ($f_{\text{edge}} = 10\text{ GHz}$):** 5G radio access with low backhaul RTT ($T_{\text{prop, edge}} = 5\text{ ms}$) and stochastic server load slowdown.
  * **Cloud Server ($f_{\text{cloud}} = 50\text{ GHz}$):** High compute capacity with larger WAN RTT ($T_{\text{prop, cloud}} = 40\text{ ms}$) and stochastic server load slowdown.

---

## 3. Offloading Policies (`policies.py`)
1. **Always Local:** Executes 100% of tasks on the mobile CPU.
2. **Always Edge:** Offloads 100% of tasks to the MEC edge server.
3. **Always Cloud:** Offloads 100% of tasks to the centralized cloud server.
4. **Adaptive (Context-Aware):** Evaluates $\{\text{Local}, \text{Edge}, \text{Cloud}\}$ per task using noisy SNR estimates ($\sigma = 3.0\text{ dB}$), filters for deadline-feasible targets ($T \le \tau_{\max}$, falling back to the minimum-latency option if none qualify), and minimizes a battery-adaptive normalized cost function:
   $$J = w_{\text{latency}}(B)\frac{T}{T_{\max}} + w_{\text{energy}}(B)\frac{E}{E_{\max}}$$
   where $w_{\text{energy}}(B)$ scales linearly from $0.50$ at $100\%$ battery up to $0.80$ as battery approaches critical levels ($< 20\%$).
   
---

## 4. Repository Structure
```text
coe446-mobile-edge-computing-offloading-simulator/
├── config.py                # 5G NR radio, CPU frequencies, server RTT, and Monte Carlo settings
├── models.py                # Shannon capacity, latency, energy, and stochastic slowdown models
├── policies.py              # Always Local, Always Edge, Always Cloud, and Adaptive policies
├── plots.py                 # Parameter sweep curves (Latency vs. Task Size, Energy vs. SNR)
├── main.py                  # Multi-seed Monte Carlo engine (10 seeds × 10,000 tasks) & bar charts
├── interactive_heatmap.py   # Interactive decision boundary visualizer across SNR and task sizes
├── results/                 # High-resolution (300 DPI) output plots
└── README.md                # Project documentation and experimental summary
```

---

## 5. How to Run

1. **Install dependencies:**
   ```bash
   pip install matplotlib numpy
   ```

2. **Run the Monte Carlo simulation and generate all figures:**
   ```bash
   python main.py
   ```

3. *(Optional)* **Launch the interactive decision boundary heatmap:**
   ```bash
   python interactive_heatmap.py
   ```

---

## 6. Experimental Results Summary (10 Seeds × 10,000 Tasks)

| Scenario | Policy | Avg. Latency (ms) | Avg. Energy (J) | Deadline Violations (%) | Target Split (L / E / C) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Normal** | Always Local | 645.8 ± 9.1 | 0.6458 ± 0.0091 | 12.3 ± 0.3% | 100 / 0 / 0% |
| **Normal** | Always Edge | 383.5 ± 4.7 | 0.4438 ± 0.0036 | 4.3 ± 0.1% | 0 / 100 / 0% |
| **Normal** | Always Cloud | 351.2 ± 3.8 | 0.4422 ± 0.0036 | 3.4 ± 0.1% | 0 / 0 / 100% |
| **Normal** | **Adaptive** | **299.6 ± 3.5** | **0.3500 ± 0.0033** | **2.1 ± 0.1%** | **41 / 22 / 37%** |
| **Battery Critical** | Always Local | 645.8 ± 9.1 | 0.6458 ± 0.0091 | 12.3 ± 0.3% | 100 / 0 / 0% |
| **Battery Critical** | Always Edge | 383.5 ± 4.7 | 0.4438 ± 0.0036 | 4.3 ± 0.1% | 0 / 100 / 0% |
| **Battery Critical** | Always Cloud | 351.2 ± 3.8 | 0.4422 ± 0.0036 | 3.4 ± 0.1% | 0 / 0 / 100% |
| **Battery Critical** | **Adaptive** | **301.8 ± 3.5** | **0.3483 ± 0.0033** | **2.1 ± 0.1%** | **45 / 18 / 37%** |
| **Latency Critical** | Always Local | 645.8 ± 9.1 | 0.6458 ± 0.0091 | 60.3 ± 0.4% | 100 / 0 / 0% |
| **Latency Critical** | Always Edge | 383.5 ± 4.7 | 0.4438 ± 0.0036 | 44.8 ± 0.6% | 0 / 100 / 0% |
| **Latency Critical** | Always Cloud | 351.2 ± 3.8 | 0.4422 ± 0.0036 | 42.6 ± 0.4% | 0 / 0 / 100% |
| **Latency Critical** | **Adaptive** | **298.7 ± 3.5** | **0.3519 ± 0.0033** | **35.4 ± 0.4%** | **39 / 24 / 38%** |

* **Battery-Critical Recommendation:** **Adaptive** achieves the lowest energy consumption (**0.3483 J**, ~46% lower than Always Local) by shifting poor-SNR tasks locally (**45%** Local split) to avoid high uplink transmission power penalties.
* **Latency-Critical Recommendation:** **Adaptive** achieves the lowest average latency (**298.7 ms**) and reduces deadline violations from **60.3%** (Always Local) down to **35.4%** (approaching the **34.98%** unavoidable violation floor).

---

## 7. Visualization Results

### Multi-Scenario Performance & Adaptive Destination Split
| Average Latency Comparison | Average Energy Comparison |
| :---: | :---: |
| ![Average Latency](results/average_latency.png) | ![Average Energy](results/average_energy.png) |

| Deadline Violation Rate | Adaptive Target Distribution |
| :---: | :---: |
| ![Deadline Violations](results/deadline_violations.png) | ![Target Distribution](results/target_distribution.png) |

### Parameter Sweep Sensitivity Analysis
| Average Latency vs. Task Size | Mobile Energy vs. Channel SNR |
| :---: | :---: |
| ![Latency vs Task Size](results/latency_vs_task_size.png) | ![Energy vs SNR](results/energy_vs_snr.png) |