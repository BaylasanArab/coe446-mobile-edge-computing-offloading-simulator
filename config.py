# This file has the default parameters for the mobile edge computing task-offloading simulation

# ---------------------------------------------------------
# 1. Mobile Device Parameters
# ---------------------------------------------------------
F_LOCAL = 1.0e9                     # Local CPU frequency: 1.0 GHz (cycles/sec)
KAPPA = 1e-27                       # Effective switched capacitance for local CPU energy
P_TX = 0.5                          # Wireless transmission power: 0.5 Watts
P_IDLE = 0.05                       # Idle power while waiting for server response: 0.05 Watts
BATTERY_CAPACITY = 5000.0           # Total battery energy budget in Joules (100% charge = 5000 J)

# ---------------------------------------------------------
# 2. Edge & Cloud Server Parameters
# ---------------------------------------------------------
F_EDGE = 10.0e9                     # Edge server CPU frequency: 10.0 GHz
F_CLOUD = 50.0e9                    # Cloud server CPU frequency: 50.0 GHz
T_PROP_EDGE = 0.005                 # Propagation + backhaul delay to Edge: 5 ms
T_PROP_CLOUD = 0.080                # Propagation + WAN backhaul delay to Cloud: 80 ms

# ---------------------------------------------------------
# 3. Wireless Channel Parameters
# ---------------------------------------------------------
BANDWIDTH = 10.0e6                  # Channel bandwidth: 10 MHz
SNR_MIN_DB = 5.0                    # Poor wireless channel (5 dB)
SNR_MAX_DB = 25.0                   # Excellent wireless channel (25 dB)

# ---------------------------------------------------------
# 4. Task Generation Ranges (for Monte Carlo Trials)
# ---------------------------------------------------------
TASK_SIZE_MIN_BITS = 0.5 * 8e6      # 0.5 MB in bits
TASK_SIZE_MAX_BITS = 5.0 * 8e6      # 5.0 MB in bits

# Computation intensity (CPU cycles per bit)
CYCLES_PER_BIT_MIN = 200
CYCLES_PER_BIT_MAX = 1000

# Default task deadline range (seconds)
DEADLINE_MIN = 0.15                 # 150 ms
DEADLINE_MAX = 0.60                 # 600 ms

# ---------------------------------------------------------
# 5. Adaptive Policy Thresholds & Weights
# ---------------------------------------------------------
BATTERY_CRITICAL_THRESHOLD = 20.0  # Prioritize energy saving when battery drops below 20%
WEIGHT_LATENCY = 0.5               # Weight for latency in normal mode
WEIGHT_ENERGY = 0.5                # Weight for energy in normal mode