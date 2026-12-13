# Multiscale adsorption workflow templates for AMS on SLURM clusters

Input templates and utilities for a multi-stage computational protocol that characterises
guest adsorption in porous frameworks with the
[Amsterdam Modeling Suite (AMS)](https://www.scm.com):

0. **Structure preparation (GFN1-xTB):** geometry optimisation of the empty framework;
   optimisation and vibrational frequency analysis of the isolated guest, which provides the
   reference chemical potential μ°; placement of guest molecules at candidate adsorption sites
   and rotational potential-energy scans of the guest orientation.
1. **Grand canonical Monte Carlo (GCMC)** sampling in the μVT ensemble (UFF4MOF-II), started
   from the empty framework or from pre-loaded configurations obtained in Stage 0, giving the
   equilibrium loading as a function of the guest chemical potential (pressure) and temperature.
2. **Semi-empirical tight-binding (GFN1-xTB)** relaxation of representative host–guest
   configurations extracted from the GCMC trajectories.
3. **Dispersion-corrected periodic DFT** (PBE-D3(BJ)/TZP, scalar-relativistic ZORA, BAND)
   single-point energies to evaluate host–guest binding energies on the relaxed geometries.

Complementary analyses in the original study comprised force-field energy decomposition,
cluster-model DFT (GFN1-xTB, ADF), molecular dynamics, nudged elastic band calculations and
cage-occupancy and packing analysis; these follow the same job-array pattern.

![Multiscale adsorption workflow](docs/workflow.svg)

The templates are generalised from scripts developed during MRes research on drug adsorption
in metal–organic frameworks. They contain no structures, data or results from that work.

## Theoretical background

Chemical potential of the guest reservoir (ideal gas) at pressure $p$ and temperature $T$:

$$\mu = \mu^{\circ} + RT \ln\left(\frac{p}{p^{\circ}}\right)$$

Loading for $n$ guest molecules per simulation cell, with guest molar mass $M_g$ and host molar
mass per cell $M_h$:

$$w = \frac{100\, n M_g}{n M_g + M_h}\ \ (\mathrm{wt\%}), \qquad q = \frac{1000\, n}{M_h}\ \ (\mathrm{mol\ kg^{-1}})$$

Host–guest binding energy, with all terms evaluated at the same level of theory and cell:

$$\Delta E_{\mathrm{bind}} = E_{\mathrm{host+guest}} - E_{\mathrm{host}} - E_{\mathrm{guest}}$$

## Contents

| File | Description |
|---|---|
| `gcmc_template.run` | GCMC at fixed μ and T (Stage 1); trial configurations are relaxed before Metropolis acceptance; UFF4MOF-II parameters |
| `xtb_geoopt_template.run` | GFN1-xTB geometry optimisation (AMS DFTB engine): framework and guest preparation (Stage 0), relaxation of GCMC configurations (Stage 2) and cluster models; optional frozen region |
| `band_singlepoint_template.run` | Periodic PBE-D3(BJ)/TZP single-point energy (BAND), scalar-relativistic ZORA (Stage 3) |
| `run_array.sh` | SLURM job-array driver; restart-safe (terminated jobs are skipped), with optional on-the-fly output compression |
| `check_progress.sh` | Reports the instantaneous number of adsorbed molecules in running GCMC jobs |
| `chemical_potential.py` | Interconverts pressure and chemical potential (kJ mol⁻¹ and hartree) |
| `gcmc_loading_from_log.py` | Extracts the loading trajectory (molecules per cell, wt%, mol kg⁻¹) from `ams.log` |
| `docs/` | Workflow schematic and example output |

## Example output

![GCMC loading trajectory, synthetic example](docs/example_gcmc_trace.svg)

*Illustrative trajectory generated from synthetic data: instantaneous loading, equilibration
cut selected by the Marginal Standard Error Rule (MSER), running average of the production
segment, and production mean ± autocorrelation-corrected standard error.*

## Usage

```bash
# 1. list one job name per line in joblist.txt (NAME.run must exist for each)
# 2. adapt the #SBATCH directives and the AMS_SETUP path in run_array.sh
sbatch --array=1-$(wc -l < joblist.txt) run_array.sh

bash check_progress.sh                                   # monitor GCMC loading
PRELOADED=<n0> bash check_progress.sh                    # GCMC started from n0 pre-adsorbed guests

python chemical_potential.py --mu0 -40.0 --T 298.15 --P 1e-4 1e-3 1e-2
python gcmc_loading_from_log.py NAME.results/ams.log --guest-mass 44.01 --host-mass 1664 -o loading.csv
python gcmc_loading_from_log.py NAME.results/ams.log --preloaded <n0> -o loading.csv
```

## Recommended practice

- Discard the initial equilibration segment objectively (e.g. MSER) and confirm stationarity
  of the production segment (e.g. Geweke diagnostic) before averaging.
- Report statistical uncertainties corrected for autocorrelation (integrated autocorrelation
  time or block averaging), and repeat state points with independent runs.
- When `PretendConverged` is enabled, report the number of trial-move relaxations that reached
  the iteration limit.
- Verify k-space and basis-set convergence for periodic DFT single points, and evaluate all
  terms of $\Delta E_{\mathrm{bind}}$ in the same cell.

## Requirements

Python ≥ 3.8 (standard library only). AMS is commercial software distributed by SCM; a valid
licence is required to run the inputs.

## Author

Deep Thumar · [LinkedIn](https://www.linkedin.com/in/deep-thumar-3a2b58216) · MIT License
