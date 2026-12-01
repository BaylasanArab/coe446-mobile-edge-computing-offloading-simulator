import random
import math
import statistics
import matplotlib
matplotlib.use("Agg") # In order to save the plots without displaying them              
import matplotlib.pyplot as plt
import config as cfg

from models import evaluate_all_options
from policies import policy_always_local, policy_always_edge, policy_always_cloud, policy_adaptive
from plots import generate_parameter_sweep_plots


SCENARIOS = ["normal", "battery_critical", "latency_critical"]

# ---------------------------------------------------------
# 1. Random Task Generation
# ---------------------------------------------------------

# Generate a deadline based on the computational workload
def generate_deadline(task_size_bits: float, cycles_per_bit: float,
                      scenario: str) -> float:

    # Calculate normalized workload
    workload = task_size_bits * cycles_per_bit
    max_workload = cfg.TASK_SIZE_MAX_BITS * cfg.CYCLES_PER_BIT_MAX
    workload_factor = math.sqrt(workload / max_workload)

    # Select deadline range based on the scenario
    if scenario == "latency_critical":
        min_deadline = cfg.DEADLINE_CRITICAL_MIN
        max_deadline = cfg.DEADLINE_CRITICAL_MAX
    else:
        min_deadline = cfg.DEADLINE_MIN
        max_deadline = cfg.DEADLINE_MAX

    # Increase the minimum deadline for demanding tasks
    adjusted_min = min_deadline + (max_deadline - min_deadline) * workload_factor

    return random.uniform(adjusted_min, max_deadline)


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

    # Generate a workload-aware task deadline
    deadline = generate_deadline(task_size, cycles_per_bit, scenario)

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

POLICY_NAMES = ["Always Local", "Always Edge", "Always Cloud", "Adaptive"]

def run_simulation(scenario: str, num_tasks: int = cfg.NUM_TASKS) -> dict:

    # Initialize performance metrics for each policy
    results = {name: {"total_latency": 0.0, "total_energy": 0.0, "violations": 0,
                      "targets": {"Local": 0, "Edge": 0, "Cloud": 0}}
               for name in POLICY_NAMES}

    unavoidable_violations = 0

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

        # Check if all execution targets violate the deadline
        if min(opt["latency"] for opt in real) > task["deadline"]:
            unavoidable_violations += 1

        # Apply offloading policies using the estimated metrics
        decisions = {
            "Always Local": policy_always_local(estimated),
            "Always Edge": policy_always_edge(estimated),
            "Always Cloud": policy_always_cloud(estimated),
            "Adaptive": policy_adaptive(
                estimated, task["battery_ratio"], task["deadline"]
            ),
        }

        # Record actual performance metrics for each policy
        for policy, decision in decisions.items():

            # Retrieve the actual metrics of the selected target
            outcome = real_by_target[decision["target"]]

            results[policy]["total_latency"] += outcome["latency"]
            results[policy]["total_energy"] += outcome["energy"]
            results[policy]["targets"][decision["target"]] += 1

            # Check whether the task exceeded its deadline
            if outcome["latency"] > task["deadline"]:
                results[policy]["violations"] += 1

    # Calculate final performance statistics
    for policy in results:
        results[policy]["avg_latency"] = results[policy]["total_latency"] / num_tasks
        results[policy]["avg_energy"] = results[policy]["total_energy"] / num_tasks
        results[policy]["violation_probability"] = results[policy]["violations"] / num_tasks

    # Store the unavoidable violation rate
    results["unavoidable_rate"] = unavoidable_violations / num_tasks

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

    # Calculate average unavoidable violation rate
    avg_unavoidable = statistics.mean(
        r["unavoidable_rate"] for r in per_seed
    )

    print(f"Average unavoidable violations: {avg_unavoidable * 100:.2f}%")

    # Calculate performance statistics across all runs
    summary = {}

    for policy in POLICY_NAMES:
        summary[policy] = {}

        # Calculate mean and standard deviation for each metric
        for metric in ["avg_latency", "avg_energy", "violation_probability"]:
            values = [r[policy][metric] for r in per_seed]
            summary[policy][metric] = (
                statistics.mean(values), statistics.stdev(values)
            )

        # Calculate the average proportion of tasks assigned to each target
        summary[policy]["targets"] = {
            t: statistics.mean(r[policy]["targets"][t] for r in per_seed) / cfg.NUM_TASKS
            for t in ["Local", "Edge", "Cloud"]
        }

    return summary


# ---------------------------------------------------------
# 4. Performance Comparison Plots
# ---------------------------------------------------------

def plot_comparison(all_results: dict, metric: str,
                    ylabel: str, title: str,
                    filename: str, scale: float = 1.0):

    # Initialize plot
    plt.figure(figsize=(10, 5))

    bar_width = 0.25
    x = range(len(POLICY_NAMES))

    # Plot each scenario
    for i, scenario in enumerate(SCENARIOS):

        # Retrieve mean and standard deviation for each policy
        means = [
            all_results[scenario][policy][metric][0] * scale
            for policy in POLICY_NAMES
        ]

        stds = [
            all_results[scenario][policy][metric][1] * scale
            for policy in POLICY_NAMES
        ]

        # Calculate bar positions
        positions = [
            p + (i - 1) * bar_width for p in x
        ]

        # Plot mean values with standard deviation error bars
        plt.bar(
            positions,
            means,
            width=bar_width,
            yerr=stds,
            capsize=3,
            label=scenario.replace("_", " ").title()
        )

    # Configure plot appearance
    plt.xticks(x, POLICY_NAMES)
    plt.ylabel(ylabel)
    plt.title(title)
    plt.legend()
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()

    # Save the plot
    plt.savefig(filename, dpi=300)
    plt.close()

    return filename

# ---------------------------------------------------------
# 5. Execution Destination Distribution Plot
# ---------------------------------------------------------

def plot_target_distribution(all_results: dict):

    plt.figure(figsize=(7, 5))
    x = range(len(SCENARIOS))
    bottom = [0.0] * len(SCENARIOS)

    # Plot the percentage of tasks assigned to each target
    for target in ["Local", "Edge", "Cloud"]:
        values = [all_results[s]["Adaptive"]["targets"][target] * 100
                  for s in SCENARIOS]
        bars = plt.bar(x, values, bottom=bottom, width=0.5, label=target)
        plt.bar_label(bars, labels=[f"{v:.1f}%" for v in values], label_type="center")
        bottom = [b + v for b, v in zip(bottom, values)]

    plt.xticks(x, [s.replace("_", " ").title() for s in SCENARIOS])
    plt.ylabel("Task Distribution (%)")
    plt.title("Adaptive Execution Destination Distribution")
    plt.ylim(0, 100)
    plt.legend(loc="upper center", bbox_to_anchor=(0.5, -0.08), ncol=3)
    plt.tight_layout()

    filename = "target_distribution.png"
    plt.savefig(filename, dpi=300)
    plt.close()

    return filename


# ---------------------------------------------------------
# 6. Simulation Execution and Results
# ---------------------------------------------------------

if __name__ == "__main__":

    all_results = {}

    # Run the simulation for each scenario
    for scenario in SCENARIOS:
        print(f"\n===== Scenario: {scenario} ({cfg.NUM_SEEDS} seeds x {cfg.NUM_TASKS} tasks) =====")

        summary = run_multi_seed(scenario)

        # Store scenario results
        all_results[scenario] = summary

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

    # Generate average latency comparison
    plot_comparison(
        all_results,
        "avg_latency",
        "Average Latency (ms)",
        "Average Latency Comparison",
        "average_latency.png",
        scale=1000
    )

    # Generate average energy comparison
    plot_comparison(
        all_results,
        "avg_energy",
        "Average Energy (J)",
        "Average Energy Consumption Comparison",
        "average_energy.png"
    )

    # Generate deadline violation comparison
    plot_comparison(
        all_results,
        "violation_probability",
        "Deadline Violation Rate (%)",
        "Deadline Violation Rate Comparison",
        "deadline_violations.png",
        scale=100
    )

    # Generate execution destination distribution plot
    print("saved", plot_target_distribution(all_results))

    # Generate parameter sweep curves
    for path in generate_parameter_sweep_plots(POLICY_NAMES):
        print("saved", path)