#!/bin/bash
#SBATCH -J assign6
#SBATCH -p short
#SBATCH -c 32
#SBATCH --mem=2G
#SBATCH -t 0:25:00
#SBATCH -o assign6/%x-%j.out
#SBATCH -e assign6/%x-%j.err

source ~/miniforge3/bin/activate
conda create -n lsh -c conda-forge lsh openjdk\<18  
conda activate lsh
conda install conda-forge::pandas   
conda install conda-forge::numpy

for D in 32 64 128; do
  for k in 10 15 20; do
    for L in 5 10 15; do
      echo "Running with D=$D, k=$k, L=$L"
      python3 lsh_lsh.py -D $D -k $k -L $L /data/courses/2025_dat470_dit066/glove/glove.840B.300d.txt queries.txt
    done
  done
done
