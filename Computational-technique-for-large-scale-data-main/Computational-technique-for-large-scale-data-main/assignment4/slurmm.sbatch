#!/bin/bash
#SBATCH -J assign4
#SBATCH -p short
#SBATCH -c 32
#SBATCH --mem=2G
#SBATCH -t 0:25:00
#SBATCH -o assign4/%x-%j.out
#SBATCH -e assign4/%x-%j.err

source ~/miniforge3/bin/activate
conda create -n pyspark -c conda-forge pyspark openjdk\<18  
conda activate pyspark
conda install conda-forge::findspark    
conda install conda-forge::pyspark

python3 pyspark_twitter_followers.py  --num-workers 32 /data/courses/2025_dat470_dit066/twitter/twitter-2010_10M.txt