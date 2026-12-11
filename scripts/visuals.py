import csv
import sys
import matplotlib
import numpy
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

matplotlib.use("Agg")

# results and visuals loco
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "src"))

from radicality.relaxation import t1, fade_curve
from radicality.noise import noisy_fade_curve, tau_og
from radicality.odmr import noisy_odmr, odmr_dip, freq_og
from radicality.spin import zfs, sspk

visuals_folder = root / "results" / "visuals"
visuals_folder.mkdir(exist_ok=True, parents=True)

# ieee-friendly sizing (1 col = 3.4 in, full page = 7.0 in)
plt.rcParams.update({"font.size": 8, "axes.labelsize": 8, "axes.titlesize": 8,
                     "legend.fontsize": 6.5, "xtick.labelsize": 7, "ytick.labelsize": 7,
                     "lines.linewidth": 1.2, "lines.markersize": 4, "savefig.dpi": 300})
column, page = 3.4, 7.0

def save(fig, name):
    fig.savefig(visuals_folder / f"{name}.pdf", bbox_inches="tight")
    fig.savefig(visuals_folder / f"{name}.png", bbox_inches="tight")
    plt.close(fig)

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

# FIGURE 1 pipeline flowchart
fig, ax = plt.subplots(figsize=(page, 1.9))
ax.set_xlim(0, 10)
ax.set_ylim(0, 3)
ax.axis("off")

def box(x, y, w, h, text):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05",
                                facecolor="#e8eef7", edgecolor="#2b4a7a", linewidth=1))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=7)

def arrow(x1, y1, x2, y2):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="->", color="#2b4a7a", linewidth=1))

box(0.1, 0.95, 1.8, 1.1, "Simulated sample\n(warming and\nradical rate)")
box(2.7, 1.9, 2.3, 0.9, "Fade test\nnoisy decay, fit T1")
box(2.7, 0.2, 2.3, 0.9, "Thermometer\nnoisy ODMR scan,\nfit dip, read warming")
box(5.9, 1.9, 2.1, 0.9, "A: no correction")
box(5.9, 0.2, 2.1, 0.9, "B: subtract thermal\ndrift using reading")
box(8.6, 0.95, 1.3, 1.1, "Flag as toxic\nif above\nthreshold")
arrow(1.95, 1.7, 2.65, 2.3)
arrow(1.95, 1.3, 2.65, 0.8)
arrow(5.05, 2.35, 5.85, 2.35)
arrow(5.05, 2.15, 5.85, 0.95)
arrow(5.05, 0.65, 5.85, 0.65)
arrow(8.05, 2.35, 8.55, 1.75)
arrow(8.05, 0.65, 8.55, 1.25)
save(fig, "fig1_pipeline")

# FIGURE 2 0 K vs 10 K examples
warm = 10 # kelvin, for the example
fig, axes = plt.subplots(1, 3, figsize=(page, 2.2))

# (a) fade curves
tau_fine = numpy.geomspace(tau_og[0], tau_og[-1], 200)
for dT, color, label in [(0, "#1f77b4", "No warming"), (warm, "#d62728", f"+{warm} K")]:
    true_t1 = t1(temperature_change=dT)
    axes[0].plot(tau_fine, fade_curve(tau_fine, true_t1), color=color, label=f"{label} ($T_1$ = {true_t1:.2f} ms)")
    axes[0].plot(tau_og, noisy_fade_curve(tau_og, true_t1, 10_000, seed=3 + dT), "o",
                 color=color, markersize=2.5)
axes[0].set_xscale("log")
axes[0].set_xlabel("Dark time (ms)")
axes[0].set_ylabel("Relative glow")
axes[0].set_title("(a) Fade test (~4% precision)")
axes[0].set_ylim(0.60, 1.04)
axes[0].legend(loc="lower left")

# (b) microwave scans, frequency shown as offset from the zero-field splitting
offset = (freq_og - zfs) * 1000 # MHz
fine = numpy.linspace(freq_og[0], freq_og[-1], 400)
for dT, color, label in [(0, "#1f77b4", "No warming"), (warm, "#d62728", f"+{warm} K")]:
    center = zfs + sspk * dT
    axes[1].plot((fine - zfs) * 1000, odmr_dip(fine, center), color=color, label=label)
    axes[1].plot(offset, noisy_odmr(freq_og, dT, 100_000_000, seed=5 + dT), "o",
                 color=color, markersize=2.5)
axes[1].set_xlabel("Frequency offset (MHz)")
axes[1].set_ylabel("Relative glow")
axes[1].set_title("(b) Microwave scan")
axes[1].set_ylim(0.968, 1.0045)
axes[1].legend(loc="upper center", ncol=2)

# (c) the same two scans subtracted: how small the shift is
scan_cold = noisy_odmr(freq_og, 0, 100_000_000, seed=5)
scan_warm = noisy_odmr(freq_og, warm, 100_000_000, seed=5 + warm)
expected = odmr_dip(fine, zfs + sspk * warm) - odmr_dip(fine, zfs)
axes[2].plot((fine - zfs) * 1000, expected * 1000, color="gray", label="Expected")
axes[2].plot(offset, (scan_warm - scan_cold) * 1000, "o", color="black", markersize=2.5, label="Simulated")
axes[2].axhline(0, color="lightgray", linewidth=0.8)
axes[2].set_xlabel("Frequency offset (MHz)")
axes[2].set_ylabel("Change in glow (x 0.001)")
axes[2].set_title(f"(c) +{warm} K minus no warming")
axes[2].legend(loc="lower right")

fig.tight_layout()
save(fig, "fig2_examples")

# FIGURE 3 when warming fools fade test + does thermometer correct it
fig, axes = plt.subplots(1, 2, figsize=(page, 2.4), sharey=True)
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
axes[0].legend(loc="upper left")
fig.tight_layout()
save(fig, "fig3_false_alarms")

# FIGURE 4 reduction, 95% interval, 80% line, best possible
data = sweep("precise", primary["photons_odmr"])
warming = [r["temperature_change"] for r in data]
reduction = [r["reduction"] for r in data]
low = [r["reduction"] - r["ci_low"] for r in data]
high = [r["ci_high"] - r["reduction"] for r in data]
ceiling = [1 - baseline / r["flag_uncorrected"] for r in data] # best possible reduction

fig, ax = plt.subplots(figsize=(column, 2.5))
ax.errorbar(warming, reduction, yerr=[low, high], fmt="o-", capsize=2, label="Reduction (95% interval)")
ax.plot(warming, ceiling, "k:", label="Best possible")
ax.axhline(0.80, color="red", linestyle="--", label="80% target")
ax.set_xlabel("Warming (K)")
ax.set_ylabel("Reduction in false alarms")
ax.set_title("Precise $T_1$, thermometer 0.55 K") # subscript t1
ax.legend(loc="lower right")
fig.tight_layout()
save(fig, "fig4_reduction")

# FIGURE 5 heatmap, reduction by warming and thermometer precision (precise t1)
photons_list = sorted({r["photons_odmr"] for r in rows if r["label"] == "sweep"})
sigmas = [sweep("precise", p)[0]["sigma_t_kelvin"] for p in photons_list]
warmings = [int(r["temperature_change"]) for r in sweep("precise", photons_list[0])] # INT TICKS SO NO .0
grid = [[r["reduction"] for r in sweep("precise", p)] for p in photons_list]

fig, ax = plt.subplots(figsize=(column, 2.5))
image = ax.imshow(grid, aspect="auto", origin="lower", vmin=0, vmax=1, cmap="viridis")
ax.set_xticks(range(len(warmings)))
ax.set_xticklabels(warmings)
ax.set_yticks(range(len(sigmas)))
ax.set_yticklabels([f"{s:.2f}" for s in sigmas])
for i, row in enumerate(grid): # each value in cell
    for j, value in enumerate(row):
        ax.text(j, i, f"{value:.2f}", ha="center", va="center", fontsize=6,
                color="white" if value < 0.6 else "black",
                fontweight="bold" if value >= 0.80 else "normal")
ax.set_xlabel("Warming (K)")
ax.set_ylabel("Thermometer precision (K)")
ax.set_title("Reduction in False Alarms (Precise $T_1$)") # subscript t1
fig.colorbar(image, label="Reduction")
fig.tight_layout()
save(fig, "fig5_heatmap")

# FIGURE 6 happens when calibration is wrong
control_labels = {
    "zero_warming": "No warming",
    "thermometer_slope_plus_25pct": "Thermometer\nslope +25%",
    "thermometer_slope_minus_25pct": "Thermometer\nslope -25%",
    "thermal_slope_plus_30pct": "Thermal slope\n+30%",
    "thermal_slope_minus_30pct": "Thermal slope\n-30%",
}
by_name = {r["label"]: r for r in rows}
names = [n for n in control_labels if n in by_name] # only the controls that were run
values = [by_name[n]["flag_corrected"] for n in names]
uncorrected = by_name[names[1]]["flag_uncorrected"] # no correction at 5 K

fig, ax = plt.subplots(figsize=(column, 2.5))
bars = ax.bar([control_labels[n] for n in names], values) # save bars to put value labels on top
ax.axhline(baseline, color="gray", linestyle=":", label="5% baseline", zorder=1) # PUT BASELINE BEHIND BARS/LABELS
ax.axhline(uncorrected, color="red", linestyle="--", label="No correction at 5 K")
ax.set_ylim(0, 0.50) # headroom at top
# exact numbers above each bar (or above 5% line so baseline does not clip text)
for bar, val in zip(bars, values):
    y_pos = max(val, baseline) + 0.008 # lift labels above 5% baseline if bar is shorter
    ax.text(bar.get_x() + bar.get_width() / 2, y_pos, f"{val:.3f}",
            ha="center", va="bottom", fontsize=6)
ax.set_ylabel("False-positive rate (corrected)")
ax.set_title("Controls at the Primary Condition")
ax.tick_params(axis="x", labelsize=6)
ax.legend(loc="center right")
fig.tight_layout()
save(fig, "fig6_controls")

# make sure
print("Saved 6 visuals in", visuals_folder)