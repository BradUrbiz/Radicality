import csv
import sys
from pathlib import Path

# find package in src/
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))


# add imports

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