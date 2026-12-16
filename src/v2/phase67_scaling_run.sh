#!/usr/bin/env bash
# Runs on Michael's machine. Never writes the original Phase6/7 result folders.
set -Eeuo pipefail
cd /home/michael/DriveScene-phase7
export PYTHONPATH=/home/michael/DriveScene-phase4/.deps-phase4:/tmp/drivescene_pdf_qa:/home/michael/.cache/drivescene-segformer-py:/home/michael/.cache/drivescene-yolo-py
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
PY=/home/michael/DriveScene/.venv-phase2/bin/python
trap 'echo "SCALING PIPELINE STOPPED at line $LINENO exit $?"' ERR
echo "WAIT FOR VERIFIED 194-SCENE REPLAY"
for ((i=0;i<180;i++)); do
  if [[ -f results/v2/phase67_scaling_actor_train/summary.json ]]; then break; fi
  sleep 10
done
test -f results/v2/phase67_scaling_actor_train/summary.json
echo "STAGE MOTION TRAIN"
"$PY" -u src/v2/phase67_scaling_motion_train.py --cohort train
echo "STAGE GEOMETRY TRAIN"
"$PY" -u src/v2/phase67_scaling_geometry_train.py
echo "STAGE DATA TRAIN/DEV"
"$PY" -u src/v2/phase67_scaling_data.py --cohort train
"$PY" -u src/v2/phase67_scaling_data.py --cohort development
echo "STAGE MODEL LEARNING CURVES AND 12-LOG OOF"
"$PY" -u src/v2/phase67_scaling_models.py --cohort train
echo "STAGE FREEZE CONFIRMATION"
"$PY" -u src/v2/phase67_scaling_freeze.py
echo "STAGE NEW CONFIRMATION PERCEPTION"
"$PY" -u src/v2/cache_phase67_scaling_confirmation.py --cohort test
"$PY" -u src/v2/phase67_scaling_replay_test.py
"$PY" -u src/v2/phase67_scaling_motion_test.py
"$PY" -u src/v2/phase67_scaling_geometry_test.py
"$PY" -u src/v2/phase67_scaling_data.py --cohort test
echo "STAGE FROZEN CONFIRMATION"
"$PY" -u src/v2/phase67_scaling_models.py --cohort test
echo "SCALING COMPUTE COMPLETE; AUDIT REQUIRED BEFORE REPORTING OR PROMOTION"
