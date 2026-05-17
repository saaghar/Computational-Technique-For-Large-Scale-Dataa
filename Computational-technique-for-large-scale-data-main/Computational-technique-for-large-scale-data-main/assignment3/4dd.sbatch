#!/bin/bash
#SBATCH -J twitter_measure_prob3_part_c
#SBATCH -p short
#SBATCH -c 32
#SBATCH --mem=2G
#SBATCH -t 0:30:00
#SBATCH -o prob3_part_c/%x-%j.out
#SBATCH -e prob3_part_c/%x-%j.err

# === Setup miljö ===
source ~/miniforge3/bin/activate

# Skapa miljö bara om den inte finns
if ! conda env list | grep -q "mrjob"; then
    conda create -n mrjob python=3.12 -y
    conda activate mrjob
    conda install -y -c conda-forge mrjob
else
    conda activate mrjob
fi

# === Filvägar ===
INPUT=/data/courses/2025_dat470_dit066/twitter/twitter-2010_10M.txt
OUTDIR=assign3measure
mkdir -p "$OUTDIR"
RESULTS=$OUTDIR/twitter_measure_results_prob_3.tsv

# Nollställ resultatsfil
echo -e "Workers\tTime_seconds" > "$RESULTS"

# === Kör experiment ===
for W in 1 2 4 8 16 32
do
    echo "=== Running with $W workers ==="
    
    START=$(python3 -c "import time; print(time.time())")
    RUN_OUTPUT=$(python3 mrjob_twitter_measure.py -w "$W" "$INPUT")
    END=$(python3 -c "import time; print(time.time())")
    
    # Tid i sekunder med decimal
    DURATION=$(python3 -c "print(round($END - $START, 2))")

    echo -e "${W}\t${DURATION}" | tee -a "$RESULTS"
    echo "$RUN_OUTPUT" > "$OUTDIR/raw_${W}workers.txt"
done
