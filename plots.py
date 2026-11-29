# This file contains the Matplotlib plotting functions for visualizing simulation performance metrics

import os
import matplotlib.pyplot as plt

# ---------------------------------------------------------
# 1. Latency vs. Task Size Plot
# ---------------------------------------------------------

# Generate and save a comparison plot of average latency across varying task sizes
def plot_latency_vs_task_size(task_sizes_bits: list, latency_results: dict, output_dir: str = "results") -> None:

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
    plt.ylabel("Average Latency (seconds)", fontsize=11)
    plt.grid(True, linestyle="--", alpha=0.6)
    plt.legend(frameon=True)

    # Save the figure and close the plot to free memory
    save_path = os.path.join(output_dir, "latency_vs_task_size.png")
    plt.tight_layout()
    plt.savefig(save_path)
    plt.close()


# ---------------------------------------------------------
# 2. Energy Consumption vs. Channel Quality (SNR) Plot
# ---------------------------------------------------------

# Generate and save a comparison plot of average mobile energy across SNR levels
def plot_energy_vs_snr(snr_values_db: list, energy_results: dict, output_dir: str = "results") -> None:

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


# ---------------------------------------------------------
# 3. Deadline Violation and Offloading Distribution Plots
# ---------------------------------------------------------