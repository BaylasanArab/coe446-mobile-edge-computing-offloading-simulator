# This file contains the analytical latency and energy models for Local, Edge, and Cloud task execution

import math
import config as cfg

# ---------------------------------------------------------
# 1. Channel Rate and Local Execution Models
# ---------------------------------------------------------

# Calculate wireless uplink data rate (bits/sec) using the Shannon theorem
def calculate_shannon_rate(snr_db: float, bandwidth: float = cfg.BANDWIDTH) -> float:

    # Here we convert SNR from decibels (dB) to linear scale
    snr_linear = 10.0 ** (snr_db / 10.0)

    # Then we compute channel capacity in bits per second
    data_rate = bandwidth * math.log2(1.0 + snr_linear)

    return data_rate


# Compute total latency and energy consumption when executing a task locally on the device
def local_execution(task_size_bits: float, cycles_per_bit: float) -> dict:

    # Here we find total CPU cycles required for the task
    total_cycles = task_size_bits * cycles_per_bit

    # Next we calculate local processing time with zero network delay
    latency = total_cycles / cfg.F_LOCAL

    # Then we compute dynamic CPU energy consumption
    energy = cfg.KAPPA * total_cycles * (cfg.F_LOCAL ** 2)

    # Return execution metrics in a unified dictionary
    return {"target": "Local", "latency": latency, "energy": energy}


# ---------------------------------------------------------
# 2. Edge Execution Model
# ---------------------------------------------------------

# Compute total latency and mobile energy consumption when offloading a task to the Edge server
def edge_execution(task_size_bits: float, cycles_per_bit: float, snr_db: float) -> dict:

    # Here we determine total required cycles and current wireless data rate
    total_cycles = task_size_bits * cycles_per_bit
    data_rate = calculate_shannon_rate(snr_db)

    # After that we calculate upload transmission time and Edge processing time
    t_tx = task_size_bits / data_rate
    t_proc = total_cycles / cfg.F_EDGE

    # We sum transmission, backhaul propagation, and processing delays
    latency = t_tx + cfg.T_PROP_EDGE + t_proc

    # Finally we compute total mobile energy during upload and idle waiting
    energy = (cfg.P_TX * t_tx) + (cfg.P_IDLE * (cfg.T_PROP_EDGE + t_proc))

    return {"target": "Edge", "latency": latency, "energy": energy}


# ---------------------------------------------------------
# 3. Cloud Execution Model
# ---------------------------------------------------------

# Compute total latency and mobile energy consumption when offloading a task to the Cloud server
def cloud_execution(task_size_bits: float, cycles_per_bit: float, snr_db: float) -> dict:

    # Determine total required cycles and wireless data rate
    ## 
    total_cycles = task_size_bits * cycles_per_bit
    data_rate = calculate_shannon_rate(snr_db)

    # Calculate transmission time and Cloud processing time
    t_tx = task_size_bits / data_rate
    t_proc = total_cycles / cfg.F_CLOUD

    # Calculate total latency
    latency = t_tx + cfg.T_PROP_CLOUD + t_proc

    # Calculate total mobile energy consumption
    energy = (cfg.P_TX * t_tx) + (cfg.P_IDLE * (cfg.T_PROP_CLOUD + t_proc))

    return {"target": "Cloud", "latency": latency, "energy": energy}

# ---------------------------------------------------------
# 4. Unified Evaluator Model
# ---------------------------------------------------------

# Evaluate latency and energy consumption for all execution options (local, edge, or cloud)
def evaluate_all_options(task_size_bits: float, cycles_per_bit: float, snr_db: float) -> list[dict]:

    # Evaluate local execution
    local = local_execution(task_size_bits, cycles_per_bit)

    # Evaluate Edge execution
    edge = edge_execution(task_size_bits, cycles_per_bit, snr_db)

    # Evaluate Cloud execution
    cloud = cloud_execution(task_size_bits, cycles_per_bit, snr_db)

    # Return all execution options
    return [local, edge, cloud]