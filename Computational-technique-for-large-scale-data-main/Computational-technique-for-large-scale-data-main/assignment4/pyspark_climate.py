import time
import argparse
from pyspark.sql import SparkSession
from pyspark.sql.functions import udf, col, to_date, unix_timestamp, avg, count, when, expr, year, desc, first
from pyspark.sql.types import IntegerType, StringType, DoubleType, StructType, StructField
import pandas as pd
import sys
import numpy as np

@udf(returnType=IntegerType())
def jdn(dt):
    """
    Computes the Julian date number for a given date.
    Parameters:
    - dt, datetime : the Gregorian date for which to compute the number

    Return value: an integer denoting the number of days since January 1, 
    4714 BC in the proleptic Julian calendar.
    """
    y = dt.year
    m = dt.month
    d = dt.day
    if m < 3:
        y -= 1
        m += 12
    a = y//100
    b = a//4
    c = 2-a+b
    e = int(365.25*(y+4716))
    f = int(30.6001*(m+1))
    jd = c+d+e+f-1524
    return jd

    
# you probably want to use a function with this signature for computing the
# simple linear regression with least squares using applyInPandas()
# key is the group key, df is a Pandas dataframe
# should return a Pandas dataframe
def lsq(key,df):
    x = df['JDN'].to_numpy(dtype=np.float64)
    y = df['TAVG_F'].to_numpy(dtype=np.float64)

    if len(x) < 2:
        beta = np.nan
    else:
        x_mean = x.mean()
        y_mean = y.mean()
        num = np.dot(x - x_mean, y - y_mean)
        den = np.dot(x - x_mean, x - x_mean)
        beta = float(num / den) if den else np.nan

    return pd.DataFrame({'STATION': [key[0]], 'NAME': [key[1]],'BETA_FPD': [beta]})


if __name__ == '__main__':
    # do not change the interface
    parser = argparse.ArgumentParser(description = \
                                    'Compute climate data.')
    parser.add_argument('-w','--num-workers',default=1,type=int,
                            help = 'Number of workers')
    parser.add_argument('filename',type=str,help='Input filename')
    args = parser.parse_args()

    t0 = time.time()

    # this bit is important: by default, Spark only allocates 1 GiB of memory 
    # which will likely cause an out of memory exception with the full data
    spark = SparkSession.builder \
            .master(f'local[{args.num_workers}]') \
            .config("spark.driver.memory", "16g") \
            .getOrCreate()
    
    # read the CSV file into a pyspark.sql dataframe and compute the things you need
   
    #reading csv file
    df_readng = (spark.read.option('header', True).option('inferSchema', True).csv(args.filename))
    t1 = time.time()
    #extracting relavant cols
    df = (df_readng.withColumn('DATE', to_date('DATE')).withColumn('JDN', jdn('DATE')).withColumn('TAVG_F', (col('TMAX') + col('TMIN')) / 2.0).filter(col('TAVG_F').isNotNull() & col('JDN').isNotNull()).cache()) 
    dataout = StructType([StructField('STATION', StringType(), False), StructField('NAME', StringType(), False), StructField('BETA_FPD',DoubleType(), True)])
    df_slope = (df.groupBy('STATION','NAME').applyInPandas(lsq, schema=dataout).filter(col('BETA_FPD').isNotNull()).cache())
    
    #
    highest_beta = df_slope.orderBy(desc('BETA_FPD')).take(5)
    positive_beta_part = df_slope.filter('BETA_FPD > 0').count()/ df_slope.count()
    beta_min, beta_q1, beta_median, beta_q3, beta_max = df_slope.approxQuantile('BETA_FPD',[0.0, 0.25, 0.5, 0.75, 1.0], 0.0)

    df_long_peri = (df.withColumn('YEAR', year('DATE')).withColumn('DECADE', (col('YEAR') / 10).cast('int') * 10).filter(col('DECADE').isin(1910, 2010)).withColumn('TAVG_C', (col('TAVG_F') - 32.0) * 5.0 / 9.0))    
    df_long_avg = (df_long_peri.groupBy('STATION','NAME', 'DECADE').agg(avg('TAVG_C').alias('TAVG_C_AVG')))
    
    df_temp_devia = (df_long_avg.groupBy('STATION', 'NAME').pivot('DECADE',[1910, 2010]).agg(first('TAVG_C_AVG')).withColumnRenamed('1910', 'AVG_1910').withColumnRenamed('2010', 'AVG_2010').withColumn('DELTA_C', col('AVG_2010') - col('AVG_1910')).filter(col('AVG_1910').isNotNull() & col('AVG_2010').isNotNull()).cache())
    
    highest_diff = df_temp_devia.orderBy(desc('DELTA_C')).take(5)
    positive_diff_part = df_temp_devia.filter('DELTA_C > 0').count()/ df_temp_devia.count()
    tdiff_min, tdiff_q1, tdiff_median, tdiff_q3, tdiff_max = df_temp_devia.approxQuantile('DELTA_C', [0.0, 0.25, 0.5, 0.75, 1.0], 0.0)


    # top 5 slopes are printed here
    # replace None with your dataframe, list, or an appropriate expression
    # replace STATIONCODE, STATIONNAME, and BETA with appropriate expressions
    print('Top 5 coefficients:')
    for row in highest_beta:
        print(f'{row.STATION} at {row.NAME} BETA={row.BETA_FPD:0.3e} °F/d')

    # replace None with an appropriate expression
    print('Fraction of positive coefficients:')
    print(positive_beta_part)

    # Five-number summary of slopes, replace with appropriate expressions
    print('Five-number summary of BETA values:')
    print(f'beta_min {beta_min:0.3e}')
    print(f'beta_q1 {beta_q1:0.3e}')
    print(f'beta_median {beta_median:0.3e}')
    print(f'beta_q3 {beta_q3:0.3e}')
    print(f'beta_max {beta_max:0.3e}')

    # Here you will need to implement computing the decadewise differences 
    # between the average temperatures of 1910s and 2010s

    # There should probably be an if statement to check if any such values were 
    # computed (no suitable stations in the tiny dataset!)

    # Note that values should be printed in celsius

    # Replace None with an appropriate expression
    # Replace STATION, STATIONNAME, and TAVGDIFF with appropriate expressions

    print('Top 5 differences:')
    for row in highest_diff:
        print(f'{row.STATION} at {row.NAME} difference {row.DELTA_C:0.1f} °C)')

    # replace None with an appropriate expression
    print('Fraction of positive differences:')
    print(positive_diff_part)

    # Five-number summary of temperature differences, replace with appropriate expressions
    print('Five-number summary of decade average difference values:')
    print(f'tdiff_min {tdiff_min:0.1f} °C')
    print(f'tdiff_q1 {tdiff_q1:0.1f} °C')
    print(f'tdiff_median {tdiff_median:0.1f} °C')
    print(f'tdiff_q3 {tdiff_q3:0.1f} °C')
    print(f'tdiff_max {tdiff_max:0.1f} °C')

    t2 = time.time()
    

    # Add your time measurements here
    # It may be interesting to also record more fine-grained times (e.g., how 
    # much time was spent computing vs. reading data)
    print(f'num workers: {args.num_workers}')
    print(f'read time: {t1 - t0:0.1f} s')
    print(f'compute time: {t2 - t1:0.1f} s')
    print(f'total time: {t2 - t0:0.1f} s')
 