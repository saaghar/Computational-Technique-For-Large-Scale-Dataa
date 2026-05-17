#!/usr/bin/env python3

import time
import argparse
import findspark
findspark.init()
from pyspark import SparkContext

def parse_line(line):
    line = line.strip()
    if ':' not in line:
        return ()

    user_id_str, follows_part = line.split(':', 1)

    try:
        user_id = int(user_id_str)
    except ValueError:
        return ()

    list_of_follower_counts = [(user_id, 0)]

    for fid in follows_part.strip().split():
        try:
            list_of_follower_counts.append((int(fid), 1))
        except ValueError:
            continue 
    return list_of_follower_counts

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description = \
                                    'Compute Twitter followers.')
    parser.add_argument('-w','--num-workers',default=1,type=int,
                            help = 'Number of workers')
    parser.add_argument('filename',type=str,help='Input filename')
    args = parser.parse_args()

    start = time.time()
    sc = SparkContext(master = f'local[{args.num_workers}]')

    lines   = sc.textFile(args.filename)
    header  = lines.first()
    data = lines.filter(lambda l: l != header) \
        .flatMap(parse_line) \
        .reduceByKey(lambda a, b: a + b) \
        .cache() 

    max_user_id, max_followers = data.max(key=lambda x: x[1])
    num_users = data.count()
    sum_followers = data.map(lambda x: x[1]).sum()
    num_zero_followers = data.filter(lambda x: x[1] == 0).count()
    avg_followers = sum_followers / num_users if num_users else 0.0
    end = time.time()
    
    total_time = end - start

    # the first ??? should be the twitter id
    print(f'max followers: {max_user_id} has {max_followers} followers')
    print(f'followers on average: {avg_followers}')
    print(f'number of user with no followers: {num_zero_followers}')
    print(f'num workers: {args.num_workers}')
    print(f'total time: {total_time}')

