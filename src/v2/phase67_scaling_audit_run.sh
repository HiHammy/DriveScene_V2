#!/usr/bin/env bash
set -euo pipefail
cd /home/michael/DriveScene-phase7
export PYTHONPATH=/home/michael/DriveScene-phase4/.deps-phase4:/tmp/drivescene_pdf_qa:/home/michael/.cache/drivescene-segformer-py:/home/michael/.cache/drivescene-yolo-py OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
echo WAIT_FOR_SUCCESSFUL_SCALING_COMPUTE
for ((i=0;i<240;i++)); do
 if grep -q 'SCALING COMPUTE COMPLETE' /tmp/phase67_scaling_run.log; then break; fi
 if grep -q 'SCALING PIPELINE STOPPED' /tmp/phase67_scaling_run.log; then echo COMPUTE_FAILED_NO_ARCHIVE; exit 1; fi
 sleep 15
done
grep -q 'SCALING COMPUTE COMPLETE' /tmp/phase67_scaling_run.log
test -f results/v2/phase67_scaling_confirmation/summary.json
/home/michael/DriveScene/.venv-phase2/bin/python -u src/v2/phase67_scaling_audit_archive.py 2>&1 | tee /tmp/phase67_scaling_audit.log
