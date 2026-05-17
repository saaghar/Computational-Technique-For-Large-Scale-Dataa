#!/bin/bash
#SBATCH -J assign3prob1c
#SBATCH -p short
#SBATCH -c 32
#SBATCH --mem=2G
#SBATCH -t 0:25:00
#SBATCH -o assign3prob3/%x-%j.out
#SBATCH -e assign3prob3/%x-%j.err

source ~/miniforge3/bin/activate
conda create -n mrjob python==3.12 mrjob
conda activate mrjob

conda install conda-forge::mrjob

python3 mrjob_twitter_followers.py -r local --num-cores 32 /data/courses/2025_dat470_dit066/twitter/twitter-2010_10M.txt > twitter_4d.tsv