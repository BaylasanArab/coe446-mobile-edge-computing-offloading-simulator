import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.widgets import Slider, Button
import config as cfg
from models import evaluate_all_options
from policies import policy_adaptive


def interactive_heatmap():
    # Fixed task size: 200 KB
    task_size_bits = 200 * 8e3
    snr_values = [i / 2 for i in range(61)]
    cycle_values = list(range(10, 1001, 10))
    target_to_code = {"Local": 0, "Edge": 1, "Cloud": 2}

    # Evaluate execution options once for each grid point
    options_grid = [
        [evaluate_all_options(task_size_bits, cycles, snr)
         for snr in snr_values]
        for cycles in cycle_values
    ]

    # Build the decision matrix using the current slider values
    def decision_matrix(battery, deadline_ms):
        return [
            [target_to_code[policy_adaptive(options, battery,
                                            deadline_ms / 1000)["target"]]
             for options in row]
            for row in options_grid
        ]

    # Initialize the heatmap
    fig, ax = plt.subplots(figsize=(9, 7))
    fig.subplots_adjust(bottom=0.27, top=0.88)
    cmap = ListedColormap(["lightgray", "lightskyblue", "lightgreen"])
    norm = BoundaryNorm([-0.5, 0.5, 1.5, 2.5], cmap.N)
    image = ax.imshow(
        decision_matrix(50, 1000),
        origin="lower", aspect="auto", interpolation="nearest",
        cmap=cmap, norm=norm,
        extent=[-0.25, 30.25, 5, 1005]
    )
    ax.set_xlim(0, 30)
    ax.set_ylim(10, 1000)
    ax.set_xlabel("SNR (dB)")
    ax.set_ylabel("Computation Intensity (cycles/bit)")
    cbar = fig.colorbar(image, ax=ax, ticks=[0, 1, 2])
    cbar.ax.set_yticklabels(["Local", "Edge", "Cloud"])
    cbar.set_label("Selected Execution Target")

    # Create interactive sliders
    battery_ax = fig.add_axes([0.23, 0.15, 0.59, 0.035])
    deadline_ax = fig.add_axes([0.23, 0.09, 0.59, 0.035])
    battery_slider = Slider(battery_ax, "Battery (%)", cfg.BATTERY_MIN,
                            cfg.BATTERY_MAX, valinit=50, valstep=1,
                            valfmt="%1.0f%%")
    deadline_slider = Slider(deadline_ax, "Deadline (ms)",
                             cfg.DEADLINE_CRITICAL_MIN * 1000,
                             cfg.DEADLINE_MAX * 1000,
                             valinit=1000, valstep=50, valfmt="%1.0f")

    # Update the heatmap whenever a slider changes
    def update(_):
        battery = battery_slider.val
        deadline = deadline_slider.val
        image.set_data(decision_matrix(battery, deadline))
        mode = "Battery-critical" if battery < cfg.BATTERY_CRITICAL_THRESHOLD else "Normal weights"
        ax.set_title(f"Adaptive Decision Heatmap - {mode}\n"
                     f"Task: 200 KB | Battery: {battery:.0f}% | "
                     f"Deadline: {deadline:.0f} ms")
        fig.canvas.draw_idle()

    battery_slider.on_changed(update)
    deadline_slider.on_changed(update)

    # Reset both sliders to their initial values
    reset_ax = fig.add_axes([0.79, 0.02, 0.13, 0.04])
    reset_button = Button(reset_ax, "Reset")

    def reset(_):
        battery_slider.reset()
        deadline_slider.reset()

    reset_button.on_clicked(reset)
    update(None)
    plt.show()


if __name__ == "__main__":
    interactive_heatmap()
