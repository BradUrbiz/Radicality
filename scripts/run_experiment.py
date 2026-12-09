import csv
import sys
from pathlib import Path

# find package in src/
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))


# add imports
from radicality.simulation import experiment, get_thresholds, detection_rate
from radicality.odmr import temperature_precision
from radicality.spin import sspk
from radicality.relaxation import trps

# settings
# run_experiment.py = full run (longer)
# run_experiment.py --fast # quick check
fast = "--fast" in sys.argv
trials = 100 if fast else 1000
threshold_trials = 200 if fast else 2000 

# save results in results/
results_folder = Path(__file__).resolve().parents[1] / "results"
results_folder.mkdir(exist_ok=True)

# measurement scenarios, more photons = more precise t1
scenarios = {"precise": 10000, "noisy": 100}

warming = {"precise": [1, 2, 3, 5, 7, 10], "noisy": [5, 10, 15, 20]}
thermometer_photons = [1000000, 10000000, 100000000, 1000000000]
# more warming for impact to show

# main test
main = {"scenario": "precise", "temperature_change": 5, "photons_odmr": 10000000}
# hypothesis supported only if the lower end of the 95% interval on
# reduction is above 0.80 

rows = [] # results in here, to be saved to CSV

# one row of csv
def add_row(label, scenario, temperature_change, photons_odmr, sigma_t, result):
    rows.append({"label": label, "scenario": scenario,
                 "temperature_change": temperature_change, "photons_odmr": photons_odmr,
                 "sigma_t_kelvin": round(sigma_t, 4),
                 "flag_uncorrected": result["flag_uncorrected"],
                 "flag_corrected": result["flag_corrected"],
                 "flag_perfect": result["flag_perfect"],
                 "reduction": result["reduction"],
                 "ci_low": result["confidence_interval_low"],
                 "ci_high": result["confidence_interval_high"]})

# warming + thermometer precision, both scenarios
for scenario, photons_t1 in scenarios.items():
    for photons_odmr in thermometer_photons:
        # precision for the figure axis
        sigma_t = temperature_precision(5, photons_odmr, trials=100)

        # thresholds depend on photon count, so set once
        # and reuse them for every warming below
        thresholds_2 = get_thresholds(threshold_trials, photons_t1, photons_odmr)

        for item in warming[scenario]:
            result = experiment(item, photons_t1, photons_odmr, trials=trials,
                                thresholds=thresholds_2)
            add_row("sweep", scenario, item, photons_odmr, sigma_t, result)
        print("done", scenario, "thermometer photons", photons_odmr)


# controls at primary condition
m = main
photons_t1 = scenarios[m["scenario"]]
sigma_t = temperature_precision(5, m["photons_odmr"], trials=100)

# each control changes 1 thing, else = same
# zero warming = correction != false alarms 
# slope +-25% = thermometer kelvin-per-shift conversion is wrong
# slope +-30%: the thermal t1 slope we correct with is wrong
controls = {
    "zero_warming": dict(temperature_change=0),
    "thermometer_slope_plus_25pct": dict(temperature_change=m["temperature_change"],
                                         odmr_slope_guess=sspk * 1.25),
    "thermometer_slope_minus_25pct": dict(temperature_change=m["temperature_change"],
                                          odmr_slope_guess=sspk * 0.75),
    "thermal_slope_plus_30pct": dict(temperature_change=m["temperature_change"],
                                     trps_guess=trps * 1.3),
    "thermal_slope_minus_30pct": dict(temperature_change=m["temperature_change"],
                                      trps_guess=trps * 0.7),
}
for name, settings in controls.items():
    warming = settings.pop("temperature_change")     # warming is own input, rest are settings
    result = experiment(warming, photons_t1, m["photons_odmr"], trials=trials, threshold_trials=threshold_trials, **settings)
    add_row(name, m["scenario"], warming, m["photons_odmr"], sigma_t, result)

# save everything
with open(results_folder / "results.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)

# real radicals still caught after the correction
toxic_rate = 0.05      # assumed extra decay rate in 1/ms (about 14% of base rate)
thresholds_2 = get_thresholds(threshold_trials, photons_t1, m["photons_odmr"])
caught = detection_rate(toxic_rate, m["temperature_change"], photons_t1,
                        m["photons_odmr"], thresholds_2, trials=trials)
with open(results_folder / "detection.txt", "w") as f:
    f.write(f"toxic samples caught at {m['temperature_change']} K warming, "
            f"radical rate {toxic_rate} per ms\n"
            f"uncorrected {caught[0]:.3f}  corrected {caught[1]:.3f}  perfect {caught[2]:.3f}\n") # floating point 3 decimals

# fact or cap on hypothesis
# find row for primary condition
primary_row = next(r for r in rows if r["label"] == "sweep"
                   and r["scenario"] == m["scenario"]
                   and r["temperature_change"] == m["temperature_change"]
                   and r["photons_odmr"] == m["photons_odmr"])

# only if the lower end of  confidence interval beats 80%
verdict = primary_row["ci_low"] > 0.80
print(f"primary: reduction {primary_row['reduction']:.3f} "
      f"(95% interval {primary_row['ci_low']:.3f} to {primary_row['ci_high']:.3f}) "
      f"hypothesis {'fact' if verdict else 'cap'}")

# best possible reduction, since corrected flags ~5% of healthy samples by design
flag = primary_row["flag_uncorrected"]
ceiling = 1 - 0.05 / flag if flag > 0 else float("nan")
print(f"uncorrected flag rate {flag:.3f}, best possible reduction {ceiling:.3f}")