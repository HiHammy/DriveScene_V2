#!/usr/bin/env bash
set -euo pipefail

cd /home/michael/DriveScene-phase3

export PYTHONPATH=/home/michael/.cache/drivescene-segformer-py
export HF_HOME=/home/michael/.cache/huggingface

PY=/home/michael/DriveScene/.venv-phase2/bin/python
MODEL=/home/michael/DriveScene/models/v2/segformer_b2_8k_recovered_20261214_best.pt
HISTORY=/home/michael/DriveScene-phase3/results/v2/segformer_b2_8k_recovery_20261214_history.csv
LOG=/home/michael/DriveScene-phase3/results/v2/segformer_b2_8k_recovery_20261214_console.log

mkdir -p "$(dirname "$MODEL")" "$(dirname "$HISTORY")"

"$PY" -u src/v2/train_segformer_b2.py \
  --manifest data/manifests/v2/bdd100k_lane_split.csv \
  --image-height 288 \
  --image-width 512 \
  --batch-size 1 \
  --head-epochs 4 \
  --finetune-epochs 8 \
  --head-learning-rate 0.001 \
  --finetune-learning-rate 0.0001 \
  --dice-weight 1.0 \
  --gradient-clip 1.0 \
  --patience 8 \
  --seed 42 \
  --model-out "$MODEL" \
  --history-out "$HISTORY" \
  2>&1 | tee "$LOG"
