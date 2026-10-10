#!/bin/bash --login
#
# Run one prefix_ladder module on one A100 (ROCS testbed).
# Usage, from the repo root:  sbatch scripts/job.sh prefix_ladder.generate --model ... --prompts ... --out ...
#
#SBATCH --job-name=ladder
#SBATCH --output=results/logs/%x-%j.out
#
#SBATCH --time=04:00:00
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64GB
#SBATCH --gres=gpu:a100:1

set -e # stop bash script on first error

source ~/miniforge3/etc/profile.d/conda.sh
conda activate finetune
cd ~/CS394E/prefix-ladder
export TOKENIZERS_PARALLELISM=false PYTHONPATH=src HF_HUB_OFFLINE=1
python -m "$@"
