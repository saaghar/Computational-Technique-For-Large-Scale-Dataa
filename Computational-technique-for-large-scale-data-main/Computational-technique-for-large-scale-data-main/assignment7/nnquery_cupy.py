import numpy as np
import argparse
import pandas as pd
import csv
import sys
import time

import cupy as cp

_time_data_host_to_device = _time_q_host_to_device = _time_result_to_host = 0.0

def linear_scan(X, Q, b=None):
    """
    Perform linear scan for querying nearest neighbor.
    X: n*d dataset
    Q: m*d queries
    b: optional batch size
    Returns an m-vector of indices I; the value I[i] is the row in X whose
    Euclidean distance to Q[i] is minimal.
    """

    global _time_data_host_to_device, _time_q_host_to_device, _time_result_to_host

    t0 = time.time()
    X = cp.asarray(X, dtype=cp.float32)
    cp.cuda.Stream.null.synchronize()
    _time_data_host_to_device = time.time() - t0

    t0 = time.time()
    Q = cp.asarray(Q, dtype=cp.float32)
    cp.cuda.Stream.null.synchronize()
    _time_q_host_to_device = time.time() - t0

    if b is None:
        b = Q.shape[0]

    n, d = X.shape
    m = Q.shape[0]

    I = cp.empty(m, dtype=cp.int64)

    x2 = cp.sum(X * X, axis=1)

    for curr_quarry in range(0, m, b):
        last_index = min(curr_quarry + b, m)
        Qb = Q[curr_quarry:last_index]
        q2 = cp.sum(Qb * Qb, axis=1, keepdims=True)
        D2 = q2 + x2[None, :] - 2.0 * Qb @ X.T
        I[curr_quarry:last_index] = cp.argmin(D2, axis=1)

    cp.cuda.Stream.null.synchronize()

    t0 = time.time()
    I_host = cp.asnumpy(I)
    _time_result_to_host = time.time() - t0

    return I_host


def load_glove(fn):
    """
    Loads the glove dataset from the file
    Returns (X,L) where X is the dataset vectors and L is the words associated
    with the respective rows.
    """
    df = pd.read_table(fn, sep = ' ', index_col = 0, header = None,
                           quoting = csv.QUOTE_NONE, keep_default_na = False)
    X = np.ascontiguousarray(df, dtype = np.float32)
    L = df.index.tolist()
    return (X, L)


def load_pubs(fn):
    """
    Loads the pubs dataset from the file
    Returns (X,L) where X is the dataset vectors (easting,northing) and 
    L is the list of names of pubs, associated with each row
    """
    df = pd.read_csv(fn)
    L = df['name'].tolist()
    X = np.ascontiguousarray(df[['easting','northing']], dtype = np.float32)
    return (X, L)


def load_queries(fn):
    """
    Loads the m*d array of query vectors from the file
    """
    return np.loadtxt(fn, delimiter = ' ', dtype = np.float32)

def load_query_labels(fn):
    """
    Loads the m-long list of correct query labels from a file
    """
    with open(fn,'r') as f:
        return f.read().splitlines()


if __name__ == '__main__':
    parser = argparse.ArgumentParser( \
          description = 'Perform nearest neighbor queries under the '
          'Euclidean metric using linear scan, measure the time '
          'and optionally verify the correctness of the results')
    parser.add_argument(
        '-d', '--dataset', type=str, required=True,
        help = 'Dataset file (must be pubs or glove)')
    parser.add_argument(
        '-q', '--queries', type=str, required=True,
        help = 'Queries file (must be compatible with the dataset)')
    parser.add_argument(
        '-l', '--labels', type=str, required=False,
        help = 'Optional correct query labels; if provided, the correctness '
        'of returned results is checked')
    parser.add_argument(
        '-b', '--batch-size', type=int, required=False,
        help = 'Size of batches')
    args = parser.parse_args()

    t1 = time.time()
    if "pubs" in args.dataset:
        (X, L) = load_pubs(args.dataset)
    elif "glove" in args.dataset:
        (X, L) = load_glove(args.dataset)
    else:
        sys.stderr.write(f"{sys.argv[0]}: error: Only glove/pubs supported\n")
        exit(1)
    t2 = time.time()

    (n, d) = X.shape
    assert len(L) == n

    t3 = time.time()
    Q = load_queries(args.queries)
    t4 = time.time()

    assert X.flags["C_CONTIGUOUS"]
    assert Q.flags["C_CONTIGUOUS"]
    assert X.dtype == np.float32
    assert Q.dtype == np.float32

    m = Q.shape[0]
    assert Q.shape[1] == d

    t5 = time.time()
    QL = None
    if args.labels is not None:
        QL = load_query_labels(args.labels)
        assert len(QL) == m
    t6 = time.time()

    I = linear_scan(X, Q, args.batch_size)
    t7 = time.time()
    assert I.shape == (m,)

    num_erroneous = 0
    if QL is not None:
        for (i, j) in enumerate(I):
            if QL[i] != L[j]:
                sys.stderr.write(
                    f'{i}-th query was erroneous: got "{L[j]}", '
                    f'but expected "{QL[i]}"\n'
                )
                num_erroneous += 1

    
    print(f"Performing {m} NN queries took", t7 - t6 - _time_data_host_to_device - _time_q_host_to_device - _time_result_to_host)
    print(f"Dataset host to device transfer : {_time_data_host_to_device} s")
    print(f"Queries host to device transfer : {_time_q_host_to_device} s")
    print(f"Results device to host transfer : {_time_result_to_host} s")
    print(f"Number of erroneous queries: {num_erroneous}")