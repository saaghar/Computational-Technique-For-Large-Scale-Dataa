#!/bin/bash
#SBATCH -J twitter_measure_prob3_part_c
#SBATCH -p short
#SBATCH -c 32
#SBATCH --mem=2G
#SBATCH -t 0:30:00
#SBATCH -o prob3_part_c/%x-%j.out
#SBATCH -e prob3_part_c/%x-%j.err

source ~/miniforge3/bin/activate
conda create -n mrjob python==3.12 mrjob
conda activate mrjob
conda install conda-forge::mrjob

INPUT=/data/courses/2025_dat470_dit066/twitter/twitter-2010_10M.txt
OUTDIR=assign3measure
mkdir -p "$OUTDIR"
RESULTS=$OUTDIR/twitter_measure_results_prob_3_core_1.tsv

for W in 4 8 16 32
do
    echo "=== Running with $W workers ==="

    RUN_OUTPUT=$(python3 mrjob_twitter_measure.py -w "$W" "$INPUT")
    printf "%s\n" "$RUN_OUTPUT" > "$OUTDIR/raw_${W}workers.txt"
done