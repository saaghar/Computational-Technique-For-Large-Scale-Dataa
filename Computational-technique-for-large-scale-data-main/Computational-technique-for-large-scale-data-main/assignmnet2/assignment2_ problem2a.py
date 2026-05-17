import os
import argparse
import sys
import time
import multiprocessing as mp

'''def get_filenames(path):
    """
    A generator function: Iterates through all .txt files in the path and
    returns the full names of the files

    Parameters:
    - path : string, path to walk through

    Yields:
    The full filenames of all files ending in .txt
    """
    for (root, dirs, files) in os.walk(path):
        for file in files:
            if file.endswith('.txt'):
                yield f'{root}/{file}'

def get_file(path):
    """
    Reads the content of the file and returns it as a string.

    Parameters:
    - path : string, path to a file

    Return value:
    The content of the file in a string.
    """
    with open(path,'r') as f:
        return f.read()'''

def count_words_in_file(file):
    """
    Counts the number of occurrences of words in the file
    Whitespace is ignored

    Parameters:
    - file, string : the content of a file

    Returns: Dictionary that maps words (strings) to counts (ints)
    """
    counts = dict()
    for word in file.split():
        if word in counts:
            counts[word] += 1
        else:
            counts[word] = 1
    return counts



def get_top10(counts):
    """
    Determines the 10 words with the most occurrences.
    Ties can be solved arbitrarily.

    Parameters:
    - counts, dictionary : a mapping from words (str) to counts (int)
    
    Return value:
    A list of (count,word) pairs (int,str)
    """
    # sort the counts by descending count, and then by word (alphabetically for tie-breaks)
    sorted_counts = sorted(counts.items(), key=lambda x: (-x[1], x[0]))
    # take the top 10 (word, count) pairs
    return sorted_counts[:10]



'''def merge_counts(dict_to, dict_from):
    """
    Merges the word counts from dict_from into dict_to, such that
    if the word exists in dict_to, then the count is added to it,
    otherwise a new entry is created with count from dict_from

    Parameters:
    - dict_to, dictionary : dictionary to merge to
    - dict_from, dictionary : dictionary to merge from

    Return value: None
    """
    for (k,v) in dict_from.items():
        if k not in dict_to:
            dict_to[k] = v
        else:
            dict_to[k] += v'''



def compute_checksum(counts):
    """
    Computes the checksum for the counts as follows:
    The checksum is the sum of products of the length of the word and its count

    Parameters:
    - counts, dictionary : word to count dictionary

    Return value:
    The checksum (int)
    """
    checksum = 0
    for (word,count) in counts.items():
        checksum += len(word) * count
    return checksum


if __name__ == '__main__':
    #Test 
    example_counts = {
        'hello': 5,
        'world': 8,
        'course': 3,
        'bar': 3,
        'test': 6,
        'python': 7,
        'data': 4,
        'science': 2,
        'chalmers': 5,
        'saghar': 9,
        'sara': 4
    }

    print("Top 10:")
    for word, count in get_top10(example_counts):
        print(f"{word}: {count}")

        print(f"Checksum: {compute_checksum(example_counts)}")
    