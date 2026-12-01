import random
import statistics
import matplotlib
matplotlib.use("Agg")               # Save plots without displaying them
import matplotlib.pyplot as plt
import config as cfg

from models import evaluate_all_options
from policies import (policy_always_local, policy_always_offload, policy_always_edge,
                      policy_always_cloud, policy_adaptive)

SCENARIOS = ["normal", "battery_critical", "latency_critical"]

# ---------------------------------------------------------
# 1. Random Task Generation
# ---------------------------------------------------------

def generate_task(scenario: str = "normal") -> dict:

    # Generate task size using a log-normal distribution
    task_size = random.lognormvariate(cfg.TASK_SIZE_LOGNORM_MU, cfg.TASK_SIZE_LOGNORM_SIGMA)

    # Limit task size to the defined range
    task_size = min(max(task_size, cfg.TASK_SIZE_MIN_BITS), cfg.TASK_SIZE_MAX_BITS)

    # Generate computation intensity and channel quality
    cycles_per_bit = random.uniform(cfg.CYCLES_PER_BIT_MIN, cfg.CYCLES_PER_BIT_MAX)
    snr_db = random.uniform(cfg.SNR_MIN_DB, cfg.SNR_MAX_DB)

    # Generate estimated SNR with channel estimation error
    snr_estimated_db = snr_db + random.gauss(0.0, cfg.SNR_ESTIMATE_STD_DB)

    # Generate random server slowdown factors
    edge_slowdown = 1.0 + random.expovariate(1.0 / cfg.SERVER_LOAD_MEAN)
    cloud_slowdown = 1.0 + random.expovariate(1.0 / cfg.SERVER_LOAD_MEAN)

    # Generate battery level based on the scenario
    if scenario == "battery_critical":
        battery = random.uniform(cfg.BATTERY_CRITICAL_MIN, cfg.BATTERY_CRITICAL_THRESHOLD)
    else:
        battery = random.uniform(cfg.BATTERY_MIN, cfg.BATTERY_MAX)

    # Generate task deadline based on the scenario
    if scenario == "latency_critical":
        deadline = random.uniform(cfg.DEADLINE_CRITICAL_MIN, cfg.DEADLINE_CRITICAL_MAX)
    else:
        deadline = random.uniform(cfg.DEADLINE_MIN, cfg.DEADLINE_MAX)

    return {
        "task_size_bits": task_size,
        "cycles_per_bit": cycles_per_bit,
        "snr_db": snr_db,
        "snr_estimated_db": snr_estimated_db,
        "edge_slowdown": edge_slowdown,
        "cloud_slowdown": cloud_slowdown,
        "battery_ratio": battery,
        "deadline": deadline
    }


# ---------------------------------------------------------
# 2. Monte Carlo Simulation
# ---------------------------------------------------------

POLICY_NAMES = ["Always Local", "Always Edge", "Always Cloud", "Always Offload", "Adaptive"]

def run_simulation(scenario: str, num_tasks: int = cfg.NUM_TASKS, keep_latencies: bool = False) -> dict:

    # Initialize performance metrics for each policy
    results = {name: {"total_latency": 0.0, "total_energy": 0.0, "violations": 0,
                      "latencies": [], "targets": {"Local": 0, "Edge": 0, "Cloud": 0}}
               for name in POLICY_NAMES}

    # Perform Monte Carlo trials
    for _ in range(num_tasks):

        # Generate a random task
        task = generate_task(scenario)

        # Evaluate execution options using estimated channel conditions
        estimated = evaluate_all_options(
            task["task_size_bits"], task["cycles_per_bit"], task["snr_estimated_db"]
        )

        # Evaluate execution options using actual channel conditions and server loads
        real = evaluate_all_options(
            task["task_size_bits"], task["cycles_per_bit"], task["snr_db"],
            task["edge_slowdown"], task["cloud_slowdown"]
        )

        real_by_target = {opt["target"]: opt for opt in real}

        # Apply offloading policies using the estimated metrics
        decisions = {
            "Always Local": policy_always_local(estimated),
            "Always Edge": policy_always_edge(estimated),
            "Always Cloud": policy_always_cloud(estimated),
            "Always Offload": policy_always_offload(estimated),
            "Adaptive": policy_adaptive(estimated, task["battery_ratio"], task["deadline"]),
        }

        # Record actual performance metrics for each policy
        for policy, decision in decisions.items():

            # Retrieve the actual metrics of the selected target
            outcome = real_by_target[decision["target"]]

            results[policy]["total_latency"] += outcome["latency"]
            results[policy]["total_energy"] += outcome["energy"]
            results[policy]["targets"][decision["target"]] += 1

            # Store individual latencies for CDF plotting
            if keep_latencies:
                results[policy]["latencies"].append(outcome["latency"])

            # Check whether the task exceeded its deadline
            if outcome["latency"] > task["deadline"]:
                results[policy]["violations"] += 1

    # Calculate final performance statistics
    for policy in results:
        results[policy]["avg_latency"] = results[policy]["total_latency"] / num_tasks
        results[policy]["avg_energy"] = results[policy]["total_energy"] / num_tasks
        results[policy]["violation_probability"] = results[policy]["violations"] / num_tasks

    return results


# ---------------------------------------------------------
# 3. Multiple-Seed Simulation
# ---------------------------------------------------------

def run_multi_seed(scenario: str) -> dict:

    # Run the simulation using different random seeds
    per_seed = []

    for k in range(cfg.NUM_SEEDS):
        random.seed(cfg.BASE_SEED + k)
        per_seed.append(run_simulation(scenario))

    # Calculate performance statistics across all runs
    summary = {}

    for policy in POLICY_NAMES:
        summary[policy] = {}

        # Calculate mean and standard deviation for each metric
        for metric in ["avg_latency", "avg_energy", "violation_probability"]:
            values = [r[policy][metric] for r in per_seed]
            summary[policy][metric] = (statistics.mean(values), statistics.stdev(values))

        # Calculate the average proportion of tasks assigned to each target
        summary[policy]["targets"] = {
            t: statistics.mean(r[policy]["targets"][t] for r in per_seed) / cfg.NUM_TASKS
            for t in ["Local", "Edge", "Cloud"]
        }

    return summary


# ---------------------------------------------------------
# 4. Latency CDF Plot
# ---------------------------------------------------------

def plot_latency_cdf(scenario: str) -> str:

    # Run the simulation and store individual task latencies
    random.seed(cfg.BASE_SEED)
    res = run_simulation(scenario, keep_latencies=True)

    plt.figure(figsize=(7, 4.5))

    # Calculate and plot the CDF for each policy
    for policy in POLICY_NAMES:
        lats = sorted(x * 1000 for x in res[policy]["latencies"])
        cdf = [(i + 1) / len(lats) for i in range(len(lats))]
        plt.plot(lats, cdf, label=policy)

    # Configure plot appearance
    plt.xscale("log")
    plt.xlabel("Latency (ms, log scale)")
    plt.ylabel("CDF")
    plt.title(f"Latency CDF - {scenario}")
    plt.grid(alpha=0.3)
    plt.legend()
    plt.tight_layout()

    # Save the plot
    filename = f"latency_cdf_{scenario}.png"
    plt.savefig(filename, dpi=150)
    plt.close()

    return filename


# ---------------------------------------------------------
# 5. Simulation Execution and Results
# ---------------------------------------------------------

if __name__ == "__main__":

    # Run the simulation for each scenario
    for scenario in SCENARIOS:
        print(f"\n===== Scenario: {scenario} ({cfg.NUM_SEEDS} seeds x {cfg.NUM_TASKS} tasks) =====")

        summary = run_multi_seed(scenario)

        # Display performance statistics for each policy
        for policy, m in summary.items():
            lat_m, lat_s = m["avg_latency"]
            eng_m, eng_s = m["avg_energy"]
            vio_m, vio_s = m["violation_probability"]
            t = m["targets"]

            print(f"{policy:15s} latency {lat_m*1000:7.1f} +/- {lat_s*1000:4.1f} ms | "
                  f"energy {eng_m:.4f} +/- {eng_s:.4f} J | "
                  f"violations {vio_m*100:5.1f} +/- {vio_s*100:3.1f}% | "
                  f"L/E/C {t['Local']*100:3.0f}/{t['Edge']*100:3.0f}/{t['Cloud']*100:3.0f}%")

        # Generate and save the latency CDF plot
        print("saved", plot_latency_cdf(scenario))
        