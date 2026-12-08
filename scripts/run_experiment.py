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