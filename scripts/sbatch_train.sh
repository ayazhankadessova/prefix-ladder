#!/bin/bash
#SBATCH --job-name=prefix-ladder
#SBATCH --gres=gpu:1
#SBATCH --constraint=a100
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=04:00:00
#SBATCH --output=results/logs/%x-%j.out

# Usage: sbatch scripts/sbatch_train.sh <model> <rung> <n> <seed>
set -euo pipefail
MODEL=$1 RUNG=$2 N=$3 SEED=$4

source .venv/bin/activate
mkdir -p results/logs

# TODO: replace with the training entry point once it exists.
echo "train model=$MODEL rung=$RUNG n=$N seed=$SEED"
