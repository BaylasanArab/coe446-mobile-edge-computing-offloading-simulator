# This file contains the Matplotlib plotting functions for visualizing simulation performance metrics

import os
import random
import statistics
import matplotlib
matplotlib.use("Agg") # In order to save the plots without displaying them 
import matplotlib.pyplot as plt
import config as cfg
from models import evaluate_all_options
from policies import policy_always_local, policy_always_edge, policy_always_cloud, policy_adaptive

# ---------------------------------------------------------
# 1. Latency vs. Task Size Plot
# ---------------------------------------------------------

# Generate and save a comparison plot of average latency across varying task sizes
def plot_latency_vs_task_size(task_sizes_bits: list, latency_results: dict, output_dir: str = "results") -> str:

    # Ensure the output folder exists before saving the image
    os.makedirs(output_dir, exist_ok=True)

    # Convert task sizes from bits to kilobytes for cleaner axis labels
    task_sizes_kb = [size / 8000.0 for size in task_sizes_bits]

    # Create a new figure with crisp resolution
    plt.figure(figsize=(8, 5), dpi=300)

    # Plot a curve for each offloading policy
    for policy_name, latencies in latency_results.items():
        plt.plot(task_sizes_kb, latencies, marker="o", linewidth=2, label=policy_name)

    # Configure axis titles, legend, and grid styling
    plt.title("Average Task Latency vs. Task Size", fontsize=13, fontweight="bold")
    plt.xlabel("Task Size (KB)", fontsize=11)
    plt.ylabel("Average Latency (ms)", fontsize=11)
    plt.grid(True, linestyle="--", alpha=0.6)
    plt.legend(frameon=True)

    # Save the figure and close the plot to free memory
    save_path = os.path.join(output_dir, "latency_vs_task_size.png")
    plt.tight_layout()
    plt.savefig(save_path)
    plt.close()

    return save_path


# ---------------------------------------------------------
# 2. Energy Consumption vs. Channel Quality (SNR) Plot
# ---------------------------------------------------------

# Generate and save a comparison plot of average mobile energy across SNR levels
def plot_energy_vs_snr(snr_values_db: list, energy_results: dict, output_dir: str = "results") -> str:

    # Ensure the output folder exists before saving the image
    os.makedirs(output_dir, exist_ok=True)

    # Create a new figure with crisp resolution
    plt.figure(figsize=(8, 5), dpi=300)

    # Plot a curve for each offloading policy
    for policy_name, energies in energy_results.items():
        plt.plot(snr_values_db, energies, marker="s", linewidth=2, label=policy_name)

    # Configure axis titles, legend, and grid styling
    plt.title("Average Mobile Energy Consumption vs. Channel Quality (SNR)", fontsize=13, fontweight="bold")
    plt.xlabel("Channel SNR (dB)", fontsize=11)
    plt.ylabel("Average Energy Consumption (Joules)", fontsize=11)
    plt.grid(True, linestyle="--", alpha=0.6)
    plt.legend(frameon=True)

    # Save the figure and close the plot to free memory
    save_path = os.path.join(output_dir, "energy_vs_snr.png")
    plt.tight_layout()
    plt.savefig(save_path)
    plt.close()

    return save_path


# Run parameter sweeps to generate both latency and energy curves
def generate_parameter_sweep_plots(policy_names: list, output_dir: str = "results") -> list[str]:

    # Sweep task sizes from 10 KB to 1000 KB
    task_sizes_bits = [kb * 8e3 for kb in [10, 50, 100, 200, 400, 600, 800, 1000]]
    latency_results = {name: [] for name in policy_names}

    random.seed(cfg.BASE_SEED)
    for size_bits in task_sizes_bits:
        acc = {name: [] for name in policy_names}

        for _ in range(500):
            cycles = random.uniform(cfg.CYCLES_PER_BIT_MIN, cfg.CYCLES_PER_BIT_MAX)
            snr_db = random.uniform(cfg.SNR_MIN_DB, cfg.SNR_MAX_DB)
            battery = random.uniform(cfg.BATTERY_MIN, cfg.BATTERY_MAX)
            deadline = random.uniform(cfg.DEADLINE_MIN, cfg.DEADLINE_MAX)

            options = evaluate_all_options(size_bits, cycles, snr_db)
            acc["Always Local"].append(policy_always_local(options)["latency"] * 1000.0)
            acc["Always Edge"].append(policy_always_edge(options)["latency"] * 1000.0)
            acc["Always Cloud"].append(policy_always_cloud(options)["latency"] * 1000.0)
            acc["Adaptive"].append(policy_adaptive(options, battery, deadline)["latency"] * 1000.0)

        for name in policy_names:
            latency_results[name].append(statistics.mean(acc[name]))

    lat_path = plot_latency_vs_task_size(task_sizes_bits, latency_results, output_dir)

    # Sweep channel SNR from 0 dB to 30 dB
    snr_values_db = [0, 5, 10, 15, 20, 25, 30]
    energy_results = {name: [] for name in policy_names}

    random.seed(cfg.BASE_SEED)
    for snr_db in snr_values_db:
        acc = {name: [] for name in policy_names}

        for _ in range(500):
            size_bits = random.uniform(cfg.TASK_SIZE_MIN_BITS, cfg.TASK_SIZE_MAX_BITS)
            cycles = random.uniform(cfg.CYCLES_PER_BIT_MIN, cfg.CYCLES_PER_BIT_MAX)
            battery = random.uniform(cfg.BATTERY_MIN, cfg.BATTERY_MAX)
            deadline = random.uniform(cfg.DEADLINE_MIN, cfg.DEADLINE_MAX)

            options = evaluate_all_options(size_bits, cycles, snr_db)
            acc["Always Local"].append(policy_always_local(options)["energy"])
            acc["Always Edge"].append(policy_always_edge(options)["energy"])
            acc["Always Cloud"].append(policy_always_cloud(options)["energy"])
            acc["Adaptive"].append(policy_adaptive(options, battery, deadline)["energy"])

        for name in policy_names:
            energy_results[name].append(statistics.mean(acc[name]))

    eng_path = plot_energy_vs_snr(snr_values_db, energy_results, output_dir)

    return [lat_path, eng_path]


# ---------------------------------------------------------
# 3. Scenario Comparison and Offloading Distribution Plots
# ---------------------------------------------------------

# Generate grouped bar charts comparing policies across scenarios
def plot_comparison(all_results: dict, policy_names: list, scenarios: list,
                    metric: str, ylabel: str, title: str,
                    filename: str, scale: float = 1.0) -> str:

    # Initialize the comparison figure
    plt.figure(figsize=(10, 5))

    bar_width = 0.25
    x = range(len(policy_names))

    # Plot bars for each simulation scenario
    for i, scenario in enumerate(scenarios):
        means = [all_results[scenario][policy][metric][0] * scale for policy in policy_names]
        stds = [all_results[scenario][policy][metric][1] * scale for policy in policy_names]
        positions = [p + (i - 1) * bar_width for p in x]
        plt.bar(positions, means, width = bar_width, yerr = stds, capsize = 3, label = scenario.replace("_", " ").title())

    # Configure axis labels, legend, and grid
    plt.xticks(x, policy_names)
    plt.ylabel(ylabel)
    plt.title(title)
    plt.legend()
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()

    # Save and close the figure
    plt.savefig(filename, dpi=300)
    plt.close()

    return filename


# Generate stacked bar chart showing Adaptive policy target selection across scenarios
def plot_target_distribution(all_results: dict, scenarios: list) -> str:

    # Initialize the stacked bar figure
    plt.figure(figsize=(7, 5))
    x = range(len(scenarios))
    bottom = [0.0] * len(scenarios)

    # Stack percentages for Local, Edge, and Cloud targets
    for target in ["Local", "Edge", "Cloud"]:
        values = [all_results[s]["Adaptive"]["targets"][target] * 100 for s in scenarios]
        bars = plt.bar(x, values, bottom=bottom, width=0.5, label=target)
        plt.bar_label(bars, labels=[f"{v:.1f}%" for v in values], label_type="center")
        bottom = [b + v for b, v in zip(bottom, values)]

    # Configure axis labels and legend placement
    plt.xticks(x, [s.replace("_", " ").title() for s in scenarios])
    plt.ylabel("Task Distribution (%)")
    plt.title("Adaptive Execution Destination Distribution")
    plt.ylim(0, 100)
    plt.legend(loc="upper center", bbox_to_anchor=(0.5, -0.08), ncol=3)
    plt.tight_layout()

    # Save and close the figure
    filename = "target_distribution.png"
    plt.savefig(filename, dpi=300)
    plt.close()

    return filename