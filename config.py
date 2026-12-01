# This file has the default parameters for the mobile edge computing task-offloading simulation

# ---------------------------------------------------------
# 1. Mobile Device Parameters
# ---------------------------------------------------------
F_LOCAL = 1.0e9                     # Local CPU frequency: 1.0 GHz (cycles/sec)
KAPPA = 1e-27                       # Effective switched capacitance for local CPU energy
P_TX = 1.0                          # Transmission power consumption: 1.0 W
P_RX = 0.3                          # Reception power consumption: 0.3 W
P_IDLE = 0.05                       # Idle power while waiting for server response: 0.05 W
E_TAIL = 0.15                       # Radio wake-up and tail energy: 0.15 J
BATTERY_CAPACITY = 5000.0           # Total battery energy budget in Joules

# ---------------------------------------------------------
# 2. Edge & Cloud Server Parameters
# ---------------------------------------------------------
F_EDGE = 10.0e9                     # Edge processing capacity: 10 GHz
F_CLOUD = 50.0e9                    # Cloud processing capacity: 50 GHz
T_PROP_EDGE = 0.005                 # Propagation + backhaul delay to Edge: 5 ms
T_PROP_CLOUD = 0.040                # Propagation + backhaul delay to Cloud: 40 ms
SERVER_LOAD_MEAN = 0.3              # Mean server slowdown due to shared workload

# ---------------------------------------------------------
# 3. Wireless Channel Parameters
# ---------------------------------------------------------

# 5G NR resource allocation
NUM_RB = 5                          # Number of allocated resource blocks
SUBCARRIERS_PER_RB = 12             # Subcarriers per resource block
SUBCARRIER_SPACING = 30e3           # Subcarrier spacing: 30 kHz

# Allocated bandwidth: 1.8 MHz
BANDWIDTH = NUM_RB * SUBCARRIERS_PER_RB * SUBCARRIER_SPACING

SNR_MIN_DB = 0.0                    # Poor wireless channel (0 dB)
SNR_MAX_DB = 30.0                   # Strong wireless channel (30 dB)

# Link-rate limitations
MAX_SPECTRAL_EFFICIENCY = 6.0       # Maximum spectral efficiency (bits/s/Hz)
IMPLEMENTATION_EFFICIENCY = 0.75    # Fraction of Shannon rate achieved in practice

# Result download
OUTPUT_RATIO = 0.05                 # Output size: 5% of input size
DOWNLINK_RATE_FACTOR = 2.0          # Downlink rate relative to uplink rate

# Channel estimation
SNR_ESTIMATE_STD_DB = 3.0           # Standard deviation of SNR estimation error (dB)

# ---------------------------------------------------------
# 4. Task Generation Ranges (for Monte Carlo Trials)
# ---------------------------------------------------------
TASK_SIZE_MIN_BITS = 10 * 8e3       # 10 KB in bits
TASK_SIZE_MAX_BITS = 1.0 * 8e6      # 1 MB in bits

# Log-normal task size distribution
TASK_SIZE_LOGNORM_MU = 13.6         # Mean of log task size (natural logarithm of bits)
TASK_SIZE_LOGNORM_SIGMA = 1.0       # Standard deviation of log task size

# Computation intensity (CPU cycles per bit)
CYCLES_PER_BIT_MIN = 10
CYCLES_PER_BIT_MAX = 1000

# Default task deadline range (seconds)
DEADLINE_MIN = 0.2                  # 200 ms
DEADLINE_MAX = 2.0                  # 2000 ms

# Battery level range (%)
BATTERY_MIN = 5.0
BATTERY_MAX = 100.0

# Battery-critical scenario (%)
BATTERY_CRITICAL_MIN = 5.0
# Upper bound is BATTERY_CRITICAL_THRESHOLD

# Latency-critical deadline range (seconds)
DEADLINE_CRITICAL_MIN = 0.05        # 50 ms
DEADLINE_CRITICAL_MAX = 0.4         # 400 ms

# Monte Carlo simulation parameters
NUM_TASKS = 10000                   # Number of tasks per run
NUM_SEEDS = 10                      # Number of independent runs per scenario
BASE_SEED = 42                      # Initial random seed

# ---------------------------------------------------------
# 5. Adaptive Policy Thresholds & Weights
# ---------------------------------------------------------
BATTERY_CRITICAL_THRESHOLD = 20.0   # Battery-critical threshold (20%)

# Weights at full battery
WEIGHT_LATENCY = 0.5
WEIGHT_ENERGY = 0.5

# Battery-critical mode weights
WEIGHT_LATENCY_CRITICAL = 0.2
WEIGHT_ENERGY_CRITICAL = 0.8