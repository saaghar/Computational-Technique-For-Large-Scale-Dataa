#!/usr/bin/env python3

import time
import argparse
import findspark
findspark.init()
from pyspark import SparkContext

def parse_line(line):
    line = line.strip()
    if ':' not in line:
        return 
    
    user_id_string, followers_parts = line.split(':', 1)
    try:
        user_id = int(user_id_string)
    except ValueError:
        return
    
    followers = followers_parts.split()
    nume_followers = len(followers)
    return (user_id, nume_followers)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description = \
                                    'Compute Twitter follows.')
    parser.add_argument('-w','--num-workers',default=1,type=int,
                            help = 'Number of workers')
    parser.add_argument('filename',type=str,help='Input filename')
    args = parser.parse_args()

    start = time.time()
    sc = SparkContext(master = f'local[{args.num_workers}]')

    lines = sc.textFile(args.filename)
    header = lines.first() # remove header
    data = lines.filter(lambda x: x != header)\
        .map(parse_line)\
        .reduceByKey(lambda x, y: x + y)
    
    max_user_id = None
    max_follow_count = -1

    sum_follows = 0
    num_users = 0
    num_zero_users = 0

    for user_id, num_follows in data.collect():
        if num_follows > max_follow_count:
            max_follow_count = num_follows
            max_user_id = user_id

        if num_follows == 0:
            num_zero_users += 1

        sum_follows += num_follows
        num_users += 1

    average_follows = sum_follows / num_users if num_users > 0 else 0
    


    end = time.time()
    
    total_time = end - start

    
    print(f'max follows: {max_user_id} follows {max_follow_count}')
    print(f'users follow on average: {average_follows}')
    print(f'number of user who follow no-one: {num_zero_users}')
    print(f'num workers: {args.num_workers}')
    print(f'total time: {total_time}')

