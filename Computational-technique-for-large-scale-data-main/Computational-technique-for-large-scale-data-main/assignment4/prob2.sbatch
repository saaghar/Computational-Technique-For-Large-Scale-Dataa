#!/bin/bash
#SBATCH -J problem_2
#SBATCH -p short
#SBATCH -c 32
#SBATCH --mem=4G
#SBATCH -t 0:25:00
#SBATCH -o problem_2/%x-%j.out
#SBATCH -e problem_2/%x-%j.err

source ~/miniforge3/bin/activate
conda create -n pyspark -c conda-forge pyspark openjdk\<18  
conda activate pyspark
conda install conda-forge::findspark    
conda install conda-forge::pyspark
conda install conda-forge::numpy
conda install conda-forge::pandas

python3 pyspark_climate.py  --num-workers 32 /data/courses/2025_dat470_dit066/climate/climate_medium.csv







