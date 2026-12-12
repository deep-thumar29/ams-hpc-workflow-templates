# AMS + SLURM workflow templates

Reusable templates for running multi-stage molecular simulation campaigns with the
[Amsterdam Modeling Suite (AMS)](https://www.scm.com) on a SLURM HPC cluster:
grand canonical Monte Carlo (GCMC) for adsorption, GFN1-xTB relaxation, and periodic
DFT (BAND) single points.

These are cleaned, general versions of scripts I wrote for my MRes research on drug
loading in metal-organic frameworks. They contain no structures, data or results.

## Files

| File | What it does |
|---|---|
| `run_array.sh` | SLURM job-array runner: one AMS job per line of `joblist.txt`, skips finished jobs, optional on-the-fly gzip of large outputs |
| `check_progress.sh` | Prints the current number of inserted molecules for each GCMC job |
| `joblist.example.txt` | Example job list |
| `gcmc_template.run` | GCMC adsorption at fixed chemical potential, with relaxation of trial structures (UFF4MOF-II) |
| `xtb_geoopt_template.run` | GFN1-xTB geometry optimisation (AMS DFTB engine), optional frozen region |
| `band_singlepoint_template.run` | Periodic DFT single point, PBE-D3(BJ)/TZP in BAND |
| `chemical_potential.py` | Converts between pressure and chemical potential: mu = mu0 + RT ln(P/P0) |
| `gcmc_loading_from_log.py` | Extracts loading vs. step from a GCMC `ams.log` into CSV (molecules per cell, wt%, mol/kg) |

## Typical workflow

1. **GCMC** with a force field gives the equilibrium loading at each pressure.
2. **GFN1-xTB** relaxes the host-guest structures taken from GCMC.
3. **Periodic DFT** (BAND, PBE-D3(BJ)) re-evaluates binding energies on the relaxed geometries.

## Usage

```bash
# 1. one job name per line in joblist.txt; NAME.run must exist for each
# 2. edit the #SBATCH lines and AMS_SETUP path in run_array.sh
sbatch --array=1-$(wc -l < joblist.txt) run_array.sh

bash check_progress.sh                                   # GCMC progress at any time

python chemical_potential.py --mu0 -40.0 --T 298.15 --P 1e-4 1e-3 1e-2
python gcmc_loading_from_log.py NAME.results/ams.log --guest-mass 44.01 --host-mass 1664 -o loading.csv
```

The Python scripts need only the standard library (Python 3.8+). AMS is commercial
software from SCM, so you need your own licence to run the inputs.

## Author

Deep Thumar, [LinkedIn](https://www.linkedin.com/in/deep-thumar-3a2b58216)

Licensed under the MIT License.
