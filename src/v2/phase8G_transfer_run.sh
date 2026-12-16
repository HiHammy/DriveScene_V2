#!/usr/bin/env bash
set -Eeuo pipefail
cd /home/michael/DriveScene-phase8
export PYTHONPATH=/home/michael/DriveScene-phase4/.deps-phase4:/tmp/drivescene_pdf_qa:/home/michael/.cache/drivescene-segformer-py:/home/michael/.cache/drivescene-yolo-py
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
PY=/home/michael/DriveScene/.venv-phase2/bin/python
trap 'echo "TRANSFER PIPELINE FAILED line $LINENO exit $?"' ERR
echo "STAGE 1/5: frozen perception cache, all 113 scenes"
"$PY" -u src/v2/cache_phase8G_transfer.py --cohort test
echo "STAGE 2/5: frozen DS-A and TTL2 replay"
"$PY" -u src/v2/phase8G_transfer_replay.py
echo "STAGE 3/5: causal motion"
"$PY" -u src/v2/phase8G_transfer_motion.py
echo "STAGE 4/5: causal geometry"
"$PY" -u src/v2/phase8G_transfer_geometry.py
echo "STAGE 5/5: exact reference eligibility and input arrays"
"$PY" -u src/v2/phase8G_transfer_data.py --cohort test
echo "TRANSFER INPUTS READY; frozen scoring next"
