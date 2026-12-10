import csv
import matplotlib
from pathlib import Path
import matplotlib.pyplot as plt

matplotlib.use("Agg")

# results and visuals loco
root = Path(__file__).resolve().parents[1]
visuals_folder = root / "results" / "visuals"
visuals_folder.mkdir(exist_ok=True, parents=True)

# read results.csv
rows = []
with open(root / "results" / "results.csv") as f:
    for item in csv.DictReader(f):
        for place in item:
            if place not in ("label", "scenario"):
                item[place] = float(item[place])
        rows.append(item)

# run_experiment.py
primary = {"scenario": "precise", "temperature_change": 5, "photons_odmr": 10_000_000}
baseline = 0.05 # healthy samples flagged this often with no warming

# sweep rows for one scenario and one thermometer, sorted by warming
def sweep(scenario, photons_odmr):
    picked = [r for r in rows if r["label"] == "sweep" and r["scenario"] == scenario
              and r["photons_odmr"] == photons_odmr]
    return sorted(picked, key=lambda r: r["temperature_change"])

# FIGURE 1 when warming fools fade test + does thermometer correct it
fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
for ax, scenario in zip(axes, ["precise", "noisy"]):
    data = sweep(scenario, primary["photons_odmr"])
    warming = [r["temperature_change"] for r in data]
    ax.plot(warming, [r["flag_uncorrected"] for r in data], "o-", label="No correction")
    ax.plot(warming, [r["flag_corrected"] for r in data], "s-", label="Thermometer correction")
    ax.plot(warming, [r["flag_perfect"] for r in data], "^--", label="Perfect thermometer")
    ax.axhline(baseline, color="gray", linestyle=":", label="5% baseline")
    ax.set_ylim(0, 1.0) # bottom margin so no sit on x axis
    ax.set_title(f"{scenario.capitalize()} $T_1$ Measurement") # capital letter precise and noisy, SUBSCRIPT T1
    ax.set_xlabel("Warming (K)")
axes[0].set_ylabel("False-positive rate") 
axes[0].legend(fontsize=8)
fig.tight_layout()
fig.savefig(visuals_folder / "figure1_false_alarms_vs_warming.pdf") 
plt.close(fig)



# FIGURE 2 reduction, 95% interval, 80% line, best possible
data = sweep("precise", primary["photons_odmr"])
warming = [r["temperature_change"] for r in data]
reduction = [r["reduction"] for r in data]
low = [r["reduction"] - r["ci_low"] for r in data]
high = [r["ci_high"] - r["reduction"] for r in data]
ceiling = [1 - baseline / r["flag_uncorrected"] for r in data] # best possible reduction

fig, ax = plt.subplots(figsize=(6, 4))
ax.errorbar(warming, reduction, yerr=[low, high], fmt="o-", capsize=3, label="Reduction (95% interval)")
ax.plot(warming, ceiling, "k:", label="Best possible")
ax.axhline(0.80, color="red", linestyle="--", label="80% target")
ax.set_xlabel("Warming (K)")
ax.set_ylabel("Reduction in false alarms")
ax.set_title("Precise $T_1$, thermometer 0.55 K") # subscript t1
ax.legend(fontsize=8)
fig.tight_layout()
fig.savefig(visuals_folder / "figure2_reduction_vs_warming.pdf") 
plt.close(fig)

# FIGURE 3 heatmap, reduction by warming and thermometer precision (precise t1)
photons_list = sorted({r["photons_odmr"] for r in rows if r["label"] == "sweep"})
sigmas = [sweep("precise", p)[0]["sigma_t_kelvin"] for p in photons_list]
warmings = [int(r["temperature_change"]) for r in sweep("precise", photons_list[0])] # INT TICKS SO NO .0
grid = [[r["reduction"] for r in sweep("precise", p)] for p in photons_list]

fig, ax = plt.subplots(figsize=(6, 4))
image = ax.imshow(grid, aspect="auto", origin="lower", vmin=0, vmax=1, cmap="viridis")
ax.set_xticks(range(len(warmings)))
ax.set_xticklabels(warmings)
ax.set_yticks(range(len(sigmas)))
ax.set_yticklabels([f"{s:.2f}" for s in sigmas])
for i, row in enumerate(grid): # each value in cell
    for j, value in enumerate(row):
        ax.text(j, i, f"{value:.2f}", ha="center", va="center",
                color="white" if value < 0.6 else "black", fontsize=8)
ax.set_xlabel("Warming (K)")
ax.set_ylabel("Thermometer precision (K)")
ax.set_title("Reduction in False Alarms (Precise $T_1$)") # subscript t1
fig.colorbar(image, label="Reduction")
fig.tight_layout()
fig.savefig(visuals_folder / "figure3_heatmap.pdf") 
plt.close(fig)

# FIGURE 4 happens when calibration is wrong
names = ["zero_warming", "thermometer_slope_plus_25pct", "thermometer_slope_minus_25pct",
         "thermal_slope_plus_30pct", "thermal_slope_minus_30pct"]
labels = ["No warming", "Thermometer\nslope +25%", "Thermometer\nslope -25%",
          "Thermal slope\n+30%", "Thermal slope\n-30%"]
by_name = {r["label"]: r for r in rows}
values = [by_name[n]["flag_corrected"] for n in names]
uncorrected = by_name["thermometer_slope_plus_25pct"]["flag_uncorrected"]

fig, ax = plt.subplots(figsize=(7, 4))
bars = ax.bar(labels, values) # save bars to put value labels on top
ax.axhline(baseline, color="gray", linestyle=":", label="5% baseline", zorder=1) # PUT BASELINE BEHIND BARS/LABELS
ax.axhline(uncorrected, color="red", linestyle="--", label="No correction at 5 K")
ax.set_ylim(0, 0.50) # headroom at top 
# exact numbers above each bar (or above 5% line so baseline does not clip text)
for bar, val in zip(bars, values):
    y_pos = max(val, baseline) + 0.008 # lift labels above 5% baseline if bar is shorter
    ax.text(bar.get_x() + bar.get_width() / 2, y_pos, f"{val:.3f}",
            ha="center", va="bottom", fontsize=8)
ax.set_ylabel("False-positive rate (corrected)") 
ax.set_title("Controls at the Primary Condition")
ax.legend(fontsize=8)
fig.tight_layout()
fig.savefig(visuals_folder / "figure4_controls.pdf") # vector pdf cuz overleaf
plt.close(fig)

# make sure
print("Saved 4 visuals in", visuals_folder)