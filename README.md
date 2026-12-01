# Mobile Edge Computing (MEC): Task-Offloading Latency–Energy Trade-off Simulator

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
Each task is characterized by input size $D$ (bits), computational intensity $C$ (CPU cycles/bit), wireless Signal-to-Noise Ratio $\text{SNR}$ (dB), remaining battery level $B \in [0, 1]$, and maximum deadline $\tau_{\max}$ (s).

* **Wireless Uplink (`models.py`):** Achievable data rate follows Shannon–Hartley capacity over a 5G NR channel ($B_w = 20\text{ MHz}$) with protocol efficiency $\eta$:
  $$R = \eta \cdot B_w \log_2(1 + \text{SNR})$$
  Transmission time is $T_{\text{tx}} = D / R$, and uplink energy is $E_{\text{tx}} = P_{\text{tx}}(\text{SNR}) \cdot T_{\text{tx}}$, including transmit power adaptation and tail-energy overhead.
* **Execution Targets (`config.py`, `models.py`):**
  * **Local CPU ($f_{\text{local}}$):** Zero network latency; dynamic energy $E_{\text{local}} = \kappa f_{\text{local}}^2 (D \cdot C)$.
  * **Edge Server ($f_{\text{edge}}$):** 5G radio access with low backhaul RTT ($T_{\text{prop, edge}}$) and stochastic load slowdown.
  * **Cloud Server ($f_{\text{cloud}} \gg f_{\text{edge}}$):** High compute speed with larger WAN propagation RTT ($T_{\text{prop, cloud}}$) and queuing jitter.

---

## 3. Offloading Policies (`policies.py`)
1. **Always Local:** Executes 100% of tasks on the mobile CPU.
2. **Always Edge:** Offloads 100% of tasks to the MEC edge server.
3. **Always Cloud:** Offloads 100% of tasks to the centralized cloud server.
4. **Adaptive (Context-Aware):** Selects $\{\text{Local}, \text{Edge}, \text{Cloud}\}$ per task using noisy SNR estimates, remaining battery $B$, and deadline urgency $\tau_{\max}$. Under low battery, it penalizes energy-heavy wireless transmissions at poor SNR; under tight deadlines, it prioritizes deadline-feasible targets while minimizing a weighted latency–energy cost.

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