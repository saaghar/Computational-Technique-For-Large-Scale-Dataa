#!/bin/bash
#SBATCH -J measure_core
#SBATCH -p short
#SBATCH -c 64
#SBATCH --mem=4G
#SBATCH -t 0:30:00
#SBATCH -o measure_core_climate/%x-%j.out
#SBATCH -e measure_core_climate/%x-%j.err

source ~/miniforge3/bin/activate
conda create -n pyspark -c conda-forge pyspark openjdk\<18  
conda activate pyspark
conda install conda-forge::findspark    
conda install conda-forge::pyspark

INPUT=/data/courses/2025_dat470_dit066/climate/climate_large.csv
OUTDIR=assign4Prob2c
mkdir -p "$OUTDIR"
RESULTS=$OUTDIR/climate.tsv

for W in 1 64
do
    echo "=== Running with $W workers ==="

    RUN_OUTPUT=$(python3 pyspark_climate.py -w "$W" "$INPUT")
    printf "%s\n" "$RUN_OUTPUT" > "$OUTDIR/raw_${W}workers.txt"
done