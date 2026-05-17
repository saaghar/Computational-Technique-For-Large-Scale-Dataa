#!/bin/bash
#SBATCH -J assign7
#SBATCH -p short
#SBATCH -c 1
#SBATCH --mem=4G
#SBATCH -t 0:30:00
#SBATCH -o assign7/%x-%j.out
#SBATCH -e assign7/%x-%j.err

source ~/miniforge3/bin/activate
conda create -n lsh -c conda-forge lsh openjdk\<18  
conda activate lsh
conda install conda-forge::pandas   
conda install conda-forge::numpy


python3 nnquery.py -d /data/courses/2025_dat470_dit066/glove/glove.840B.300d.txt -q /data/courses/2025_dat470_dit066/glove/glove.840B.300d_queries_medium.txt -l /data/courses/2025_dat470_dit066/glove/glove.840B.300d_queries_medium_names.txt -b 64