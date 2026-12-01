# This file contains the analytical latency and energy models for Local, Edge, and Cloud task execution

import math
import config as cfg

# ---------------------------------------------------------
# 1. Channel Rate and Local Execution Models
# ---------------------------------------------------------

# Calculate the practical wireless data rate (bits/sec)
def calculate_link_rate(snr_db: float, bandwidth: float = cfg.BANDWIDTH) -> float:

    # Convert SNR from decibels (dB) to linear scale
    snr_linear = 10.0 ** (snr_db / 10.0)

    # Calculate spectral efficiency using Shannon's theorem (bits/sec/Hz)
    spectral_efficiency = math.log2(1.0 + snr_linear)

    # Apply the maximum spectral efficiency limit
    spectral_efficiency = min(spectral_efficiency, cfg.MAX_SPECTRAL_EFFICIENCY)

    # Calculate the data rate accounting for implementation losses
    data_rate = bandwidth * spectral_efficiency * cfg.IMPLEMENTATION_EFFICIENCY

    return data_rate


# Compute total latency and energy consumption for local execution
def local_execution(task_size_bits: float, cycles_per_bit: float) -> dict:

    # Calculate total required CPU cycles
    total_cycles = task_size_bits * cycles_per_bit

    # Calculate local processing time with zero network delay
    latency = total_cycles / cfg.F_LOCAL

    # Calculate dynamic CPU energy consumption
    energy = cfg.KAPPA * total_cycles * (cfg.F_LOCAL ** 2)

    return {"target": "Local", "latency": latency, "energy": energy}


# ---------------------------------------------------------
# 2. Edge Execution Model
# ---------------------------------------------------------

# Compute total latency and mobile energy consumption for Edge execution
def edge_execution(task_size_bits: float, cycles_per_bit: float, snr_db: float,
                   slowdown: float = 1.0) -> dict:

    # Calculate total required CPU cycles and wireless data rate
    total_cycles = task_size_bits * cycles_per_bit
    data_rate = calculate_link_rate(snr_db)

    # Calculate upload time and Edge processing time
    t_tx = task_size_bits / data_rate
    t_proc = (total_cycles / cfg.F_EDGE) * slowdown

    # Calculate result download time
    output_bits = task_size_bits * cfg.OUTPUT_RATIO
    t_rx = output_bits / (data_rate * cfg.DOWNLINK_RATE_FACTOR)

    # Calculate total latency
    latency = t_tx + cfg.T_PROP_EDGE + t_proc + t_rx

    # Calculate total mobile energy consumption
    energy = (cfg.P_TX * t_tx) \
           + (cfg.P_IDLE * (cfg.T_PROP_EDGE + t_proc)) \
           + (cfg.P_RX * t_rx) \
           + cfg.E_TAIL

    return {"target": "Edge", "latency": latency, "energy": energy}


# ---------------------------------------------------------
# 3. Cloud Execution Model
# ---------------------------------------------------------

# Compute total latency and mobile energy consumption for Cloud execution
def cloud_execution(task_size_bits: float, cycles_per_bit: float, snr_db: float,
                    slowdown: float = 1.0) -> dict:

    # Calculate total required CPU cycles and wireless data rate
    total_cycles = task_size_bits * cycles_per_bit
    data_rate = calculate_link_rate(snr_db)

    # Calculate upload time and Cloud processing time
    t_tx = task_size_bits / data_rate
    t_proc = (total_cycles / cfg.F_CLOUD) * slowdown

    # Calculate result download time
    output_bits = task_size_bits * cfg.OUTPUT_RATIO
    t_rx = output_bits / (data_rate * cfg.DOWNLINK_RATE_FACTOR)

    # Calculate total latency
    latency = t_tx + cfg.T_PROP_CLOUD + t_proc + t_rx

    # Calculate total mobile energy consumption
    energy = (cfg.P_TX * t_tx) \
           + (cfg.P_IDLE * (cfg.T_PROP_CLOUD + t_proc)) \
           + (cfg.P_RX * t_rx) \
           + cfg.E_TAIL

    return {"target": "Cloud", "latency": latency, "energy": energy}


# ---------------------------------------------------------
# 4. Unified Evaluator Model
# ---------------------------------------------------------

# Evaluate latency and energy consumption for all execution options
# Server slowdown factors default to 1.0 when server load is unknown
def evaluate_all_options(task_size_bits: float, cycles_per_bit: float, snr_db: float,
                         edge_slowdown: float = 1.0, cloud_slowdown: float = 1.0) -> list[dict]:

    # Evaluate local execution
    local = local_execution(task_size_bits, cycles_per_bit)

    # Evaluate Edge execution
    edge = edge_execution(task_size_bits, cycles_per_bit, snr_db, edge_slowdown)

    # Evaluate Cloud execution
    cloud = cloud_execution(task_size_bits, cycles_per_bit, snr_db, cloud_slowdown)

    # Return all execution options
    return [local, edge, cloud]