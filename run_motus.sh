#!/bin/bash
#SBATCH --job-name=motus_robotwin_evaluation
#SBATCH --partition=yukaichenglab
#SBATCH --gres=gpu:8
#SBATCH --nodelist=gnho031
#SBATCH -o policy/Motus/slurm_logs/out.log
#SBATCH -e policy/Motus/slurm_logs/err.log
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=24
#SBATCH --mem=128gb
#SBATCH --time=3-00:00

echo "========== SLURM Job Info =========="
echo "Job ID: $SLURM_JOB_ID"
echo "Node: $SLURMD_NODENAME"
echo "Start time: $(date)"
echo "===================================="

# load module
module load vulkan
module load cuda

source ~/.bashrc
conda activate RoboTwin
cd ~/RoboTwin

cd policy/Motus

bash auto_eval.sh

# 打印结束信息
echo "========== Job Finished =========="
echo "End time: $(date)"
echo "=================================="
