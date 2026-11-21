#!/bin/bash
# Rerun of the three S2 MARLISA jobs of the Phase B grid that ran out of memory at 8 GB after about 29,000 steps (ISS-042; jobs 22719857, 22719863, 22719869).
# Same arguments as submit_phase_b.sh (100,000 training steps, 6-hour training cap, reward "bill", seeds 0 to 2), so the result is comparable with the S1 and S3
# MARLISA cells; only the memory request and the walltime margin differ. Run from the deployed directory on UBELIX (~/SuisseCL_phaseB) after deploy_phase_b.sh.
# MEM and TIME override the memory request and walltime (defaults 64G and 10:00:00: 8 times the memory that failed, 4 hours beyond the training cap; at 64G the free QoS memory-minute cap lets two of the three jobs run at once). Submitted 2026-11-21 as jobs 22994550, 22994558, 22994560 on the original grid code (5f61a67, not redeployed). Prints "name jobid" per job.
set -euo pipefail
mkdir -p logs
MEM=${MEM:-64G}
TIME=${TIME:-10:00:00}
for s in 0 1 2; do
  rm -rf "swiss/experiments/rl_results/s2_marlisa_bill_weeks_s$s"     # partial output of the failed run (config and curve only)
  echo "pb_s2_marl_s$s $(sbatch --parsable --job-name="pb_s2_marl_s$s" --time="$TIME" --mem="$MEM" swiss/hpc/train.sbatch marlisa --scenario s2 --reward bill --seed "$s" --train-steps 100000 --max-hours 6)"
done
