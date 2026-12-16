#!/usr/bin/env bash
set -Eeuo pipefail
cd /home/michael/DriveScene-phase8
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
trap 'echo "SCORING FAILED line $LINENO exit $?"' ERR
for ((i=0;i<360;i++)); do
 if grep -q 'TRANSFER PIPELINE FAILED' results/v2/phase8G_transfer_pipeline.log; then
  echo "PIPELINE FAILURE; scoring not started"
  exit 1
 fi
 if grep -q 'TRANSFER INPUTS READY' results/v2/phase8G_transfer_pipeline.log; then
  break
 fi
 sleep 10
done
grep -q 'TRANSFER INPUTS READY' results/v2/phase8G_transfer_pipeline.log
/home/michael/DriveScene/.venv-phase2/bin/python -u src/v2/phase8G_predict.py
/home/michael/DriveScene/.venv-clrernet/bin/python -u src/v2/phase8G_score.py
/home/michael/DriveScene/.venv-clrernet/bin/python -u src/v2/phase8G_finalize.py
