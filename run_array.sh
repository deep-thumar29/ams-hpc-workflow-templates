#!/bin/bash
#SBATCH --partition=nodes          # edit for your cluster
#SBATCH --nodes=1
#SBATCH --ntasks=16                # 1 is enough for force-field GCMC; use more for DFT
#SBATCH --time=72:00:00
#SBATCH --job-name=ams_array
#SBATCH --output=ams_%A_%a.slurm.out
# -----------------------------------------------------------------------------
# Run one AMS job per SLURM array task.
# joblist.txt holds one job name per line; NAME.run is the AMS input for that
# job (see the *_template.run files).
#
#   sbatch --array=1-$(wc -l < joblist.txt) run_array.sh
#   sbatch --array=1-40%8 run_array.sh        # at most 8 jobs at a time
#
# Jobs whose output already contains "NORMAL TERMINATION" are skipped, so the
# same command can be resubmitted safely after a crash or time-out.
# Set GZIP_OUTPUT=1 to compress very large text output (e.g. long GCMC runs)
# on the fly; read it later with:  zcat NAME.out.gz | less
# -----------------------------------------------------------------------------
AMS_SETUP=${AMS_SETUP:-$HOME/ams/amsbashrc.sh}   # path to your AMS environment script
GZIP_OUTPUT=${GZIP_OUTPUT:-0}

source "$AMS_SETUP"
[ -x "$AMSBIN/ams" ] || { echo "ERROR: AMS did not load from $AMS_SETUP"; exit 1; }
export NSCM=${SLURM_NTASKS:-1}

name=$(sed -n "${SLURM_ARRAY_TASK_ID}p" joblist.txt)
[ -z "$name" ] && { echo "no job for index $SLURM_ARRAY_TASK_ID"; exit 0; }

if [ "$GZIP_OUTPUT" = "1" ]; then out="${name}.out.gz"; check="zgrep -q"
else out="${name}.out"; check="grep -q"; fi

if $check "NORMAL TERMINATION" "$out" 2>/dev/null; then
  echo "skip $name (already finished)"; exit 0
fi
rm -rf "${name}.results"
echo "run $name with $NSCM process(es) on $(hostname)  $(date)"

if [ "$GZIP_OUTPUT" = "1" ]; then
  sh "${name}.run" 2>&1 | gzip -c > "$out"
else
  sh "${name}.run" > "$out" 2>&1
fi

if $check "NORMAL TERMINATION" "$out"; then
  echo "done $name  $(date)"
else
  echo "WARNING: $name did not finish normally - check $out"
fi
