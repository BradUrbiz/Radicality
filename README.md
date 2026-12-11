# Radicality [![PyPI version](https://img.shields.io/pypi/v/radicality.svg)](https://pypi.org/project/radicality/)

**An Integrated Nanodiamond ODMR Thermometry and T<sub>1</sub> Relaxometry Engine for Mitigating Thermal False Positives in Preclinical Toxicity Screening**

An open-source Python quantum-sensing simulator (`QuTiP`, `NumPy`, `SciPy`) modeling the $S = 1$ ground-state spin Hamiltonian of nitrogen-vacancy (NV) nanodiamonds alongside $T_1$ spin-lattice relaxometry to decouple thermal drift from free-radical toxicity signals.

---

## Pre-Registered Hypothesis & Design

*Formulated prior to running the full experiment.*

- **Hypothesis:** Pairing $T_1$ relaxometry with ODMR thermometry reduces temperature-induced false positives by more than **80%**:

```math
\text{Reduction} = \frac{\text{Flag}_{\text{uncorrected}} - \text{Flag}_{\text{corrected}}}{\text{Flag}_{\text{uncorrected}}}
```

<br>

- **Primary Condition & Decision Rule:** Precise $T_1$ ($\approx 4\%$ precision, $10{,}000$ $T_1$ photons), $+5\text{ K}$ warming, and ODMR precision $\sigma_T \approx 0.55\text{ K}$ ($10^7$ ODMR photons), calibrated against a 5% healthy false-alarm baseline. Supported only if the lower bound of the 95% bootstrap confidence interval exceeds **0.80**.
- **Simulation Scope:** `scripts/run_experiment.py` evaluates **45 conditions** (`40` sweep cells across precise/noisy $T_1$, warming levels, and ODMR photon budgets + `5` calibration/null controls) with `1,000` test trials per condition and `2,000`-trial baseline calibrations (`74,000` simulated measurements total).

---

## Key Results

### Primary Condition ($+5\text{ K}$ Warming, Precise T<sub>1</sub>, $\sigma_T = 0.55\text{ K}$)

| Estimator / Check | Healthy Flagged | Reduction (95% Confidence Interval) | Toxic Detection ($0.05\text{ ms}^{-1}$) |
| :--- | :---: | :---: | :---: |
| **No correction** ($T_1$ only) | **45.4%** | — | **100.0%** |
| **ODMR correction** ($T_1$ + ODMR) | **5.8%** | **0.872 (0.842 to 0.903)** | **95.8%** |
| **Perfect thermometer** (oracle $\Delta T$) | **6.0%** | 0.868 | **95.7%** |

- **Hypothesis supported:** The lower 95% confidence interval bound (`0.842`) clears `0.80` and reaches **~98%** of the `0.890` theoretical ceiling ($1 - 0.05 / 0.454$), with only a 4.2-point sensitivity trade-off.
- **Regime boundaries:** Reduction meets the 80% target from **5 K upward** (`0.87` at `5 K`, `0.91` at `7 K`, `0.93` at `10 K`) and stays invariant (`0.86–0.87`) across ODMR precision from `0.06 K` to `1.75 K`. In the noisy $T_1$ regime ($\approx 40\%$ precision, `100` photons), shot noise masks thermal drift (`6.5%` to `10.4%` uncorrected up to `+20 K`), making correction unnecessary.
- **Calibration controls:** Zero warming holds at `5.0%` false alarms. Under-correcting slopes by 25–30% drops reduction to `0.69–0.77`, while over-correcting pushes healthy flags below baseline (`2.7%–2.9%`), which risks masking true radicals.

---

## Quickstart & Structure

### Option 1: Install from PyPI (Library Usage)

```bash
pip install radicality
```

```python
from radicality.simulation import experiment

res = experiment(temperature_change=5, photons_t1=10_000, photons_odmr=10_000_000)
print(res["reduction"], res["confidence_interval_low"], res["confidence_interval_high"])
```

### Option 2: Clone Repo (Full 45-Condition Study & Figures)

```text
Radicality/
├── src/radicality/       # spin.py, relaxation.py, odmr.py, noise.py, simulation.py
├── scripts/              # run_experiment.py (45-condition sweep), visuals.py (Figures 1–4)
├── tests/                # 27 pytest unit tests
└── results/              # results.csv, detection.txt, and visuals/
```

All random seeds are fixed for exact reproducibility:

```bash
git clone https://github.com/BradUrbiz/Radicality.git
cd Radicality
python -m venv .venv
source .venv/bin/activate          # macOS / Linux
# .venv\Scripts\activate           # Windows

pip install -e .
python -m pytest                   # Run 27 unit tests
python scripts/run_experiment.py   # Run full 45-condition study (--fast for quick check)
python scripts/visuals.py          # Generate Figures 1–6 in results/visuals/
```

---

## Limitations & Sources

- **Limitations:** This is a computational simulation without paired laboratory $T_1$, ODMR, and radical-concentration measurements. Radical toxicity is modeled as an added decay rate (`0.05 ms⁻¹`) rather than a chemical concentration, with assumed ODMR dip parameters (`10 MHz` half-width, `3%` depth), single-exponential $T_1$ decay (`2.80 ms` slow component, omitting Barbosa et al.'s `0.23 ms` fast component), a linear bulk-diamond temperature slope (`0.0041 ms⁻¹K⁻¹`), uniform baseline $T_1$ across samples, and fixed `2,000`-trial baseline thresholds during bootstrap resampling.
- **Data & Literature:**
  - **Acosta et al. (2010)**, *Phys. Rev. Lett.* 104, 070801 — NV zero-field splitting temperature shift (`-74.2 kHz/K`).
  - **Barbosa et al. (2024)**, "Probing the fluctuating magnetic field of Fe-triazole spin-crossover thin-layers with nitrogen-vacancy centers in diamond" (*arXiv:2411.14454*; dataset `Data_v2` at [Zenodo 14715400](https://zenodo.org/records/14715400)) — bare-diamond baseline $T_1 = 2.80\text{ ms}$ and thermal relaxation slope $0.0041\text{ ms}^{-1}\text{K}^{-1}$.
  - **Barbosa et al. (2024)**, "Temperature dependence of charge conversion during NV-center relaxometry in nanodiamond," *Phys. Rev. Research* 6, 023078 — temperature-driven $T_1$ shortening in nanodiamonds.
  - **Doherty et al. (2013)**, *Phys. Rep.* 528, 1 — ground-state zero-field splitting (`2.87 GHz`) and electron gyromagnetic ratio (`28 GHz/T`).
  - **Zhang et al. (2024)**, *PNAS* (`10.1073/pnas.2317921121`) — tissue-level $T_1$ noise (`~30–40%`) used to calibrate the noisy-$T_1$ regime.

---

**Author:** Brad Urbiztondo  
*Thanks to the Quantum Computing Research So
ciety (formerly Do Quantum) at the University of Maryland,
College Park, for providing the foundational quantum comput
ing background and mentorship needed for this project, with
special appreciation to Ben and Wilson for their consistent
guidance and availability. I also expresse gratitude
to the faculty of the Quantum Technology Center (QTC) at the
University of Maryland, particularly Dr. John Blanchard and
Dr. Ronald Walsworth, for clarifying the scope of this work.
Finally, credit is due to Mosinmiloluwa Ojeyomi for introduc
ing the foundational paper by Zhang et al. that inspired
Radicality. The open-source simulation code is available at
https://github.com/BradUrbiz/Radicality, and the thermal
calibration uses data from Zenodo record 14715400.