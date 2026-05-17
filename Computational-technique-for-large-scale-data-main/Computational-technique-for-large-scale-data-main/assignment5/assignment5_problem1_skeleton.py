#!/usr/bin/env python3

import argparse

def rol32(x,k):
    """Auxiliary function (left rotation for 32-bit words)"""
    return ((x << k) | (x >> (32-k))) & 0xffffffff

def murmur3_32(key, seed):
    """Computes the 32-bit murmur3 hash"""
    utf_encoded = bytearray(key.encode('utf-8'))
    length = len(utf_encoded)
    
    c1 = 0xcc9e2d51
    c2 = 0x1b873593
    r1 = 15
    r2 = 13
    m = 5
    n = 0xe6546b64

    hash_value = seed
    i = 0

    while (i <= length-4):
        k = (utf_encoded[i]) | (utf_encoded[i + 1] << 8) | (utf_encoded[i + 2] << 16) | (utf_encoded[i + 3] << 24)
        k = (k * c1) & 0xFFFFFFFF
        k = rol32(k, r1)
        k = (k * c2) & 0xFFFFFFFF

        hash_value ^= k
        hash_value = rol32(hash_value, r2)
        hash_value = (hash_value * m + n) & 0xFFFFFFFF

        i += 4

    tail = utf_encoded[length & ~3:]
    k = 0

    for i in range(len(tail) - 1, -1, -1):
        k <<= 8
        k |= tail[i]


    if len(tail) > 0:
        k = (k * c1) & 0xFFFFFFFF
        k = rol32(k, r1)
        k = (k * c2) & 0xFFFFFFFF
        hash_value ^= k

    hash_value ^= length
    hash_value ^= (hash_value >> 16)
    hash_value = (hash_value * 0x85ebca6b) & 0xFFFFFFFF
    hash_value ^= (hash_value >> 13)
    hash_value = (hash_value * 0xc2b2ae35) & 0xFFFFFFFF
    hash_value ^= (hash_value >> 16)

    return hash_value
    

def auto_int(x):
    """Auxiliary function to help convert e.g. hex integers"""
    return int(x,0)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        description='Computes MurMurHash3 for the keys.'
    )
    parser.add_argument('key',nargs='*',help='key(s) to be hashed',type=str)
    parser.add_argument('-s','--seed',type=auto_int,default=0,help='seed value')
    args = parser.parse_args()

    seed = args.seed
    for key in args.key:
        h = murmur3_32(key,seed)
        print(f'{h:#010x}\t{key}')

        