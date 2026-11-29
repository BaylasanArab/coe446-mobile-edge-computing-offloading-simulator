# This file contains the task offloading decision policies for Local, Edge, and Cloud execution

import config as cfg

# ---------------------------------------------------------
# 1. Adaptive Offloading Policy
# ---------------------------------------------------------

# Select the best execution target based on battery level, task deadline, and weighted cost
def policy_adaptive(options: list[dict], battery_ratio: float, max_deadline: float) -> dict:

    # Adjust latency and energy weights when battery drops below the critical threshold
    if battery_ratio < cfg.BATTERY_CRITICAL_THRESHOLD:
        w_latency = 0.2
        w_energy = 0.8
    else:
        w_latency = cfg.WEIGHT_LATENCY
        w_energy = cfg.WEIGHT_ENERGY

    # Filter options that meet the maximum allowed task deadline
    valid_options = [opt for opt in options if opt["latency"] <= max_deadline]

    # Fall back to the fastest available option if all targets violate the deadline
    if not valid_options:
        return min(options, key=lambda opt: opt["latency"])

    # Normalize latency and energy values across valid options for fair comparison
    max_lat = max(opt["latency"] for opt in valid_options) or 1e-9
    max_eng = max(opt["energy"] for opt in valid_options) or 1e-9

    # Pick the execution option that minimizes the combined weighted cost
    best_option = min(valid_options, key=lambda opt: (w_latency * (opt["latency"] / max_lat)) + (w_energy * (opt["energy"] / max_eng)))

    return best_option


# ---------------------------------------------------------
# 2. Baseline Offloading Policies
# ---------------------------------------------------------
# Always select local execution regardless of task or network conditions
def policy_always_local(options: list[dict]) -> dict:

    for opt in options:
        if opt["target"] == "Local":
            return opt


# Always offload the task to the fastest remote execution target
def policy_always_offload(options: list[dict]) -> dict:

    # Exclude local execution
    remote_options = [opt for opt in options if opt["target"] != "Local"]

    # Select the remote option with the lowest latency
    return min(remote_options, key=lambda opt: opt["latency"])