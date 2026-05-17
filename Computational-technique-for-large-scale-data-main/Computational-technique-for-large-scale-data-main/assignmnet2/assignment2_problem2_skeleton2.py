import os
import argparse
import sys
import time
import multiprocessing as mp
from collections import Counter
import re


def get_filenames(path):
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
        return f.read()

def count_words_in_file(filename_queue,wordcount_queue,batch_size):
    """
    Counts the number of occurrences of words in the file
    Performs counting until a None is encountered in the queue
    Counts are stored in wordcount_queue
    Whitespace is ignored

    Parameters:
    - filename_queue, multiprocessing queue :  will contain filenames and None as a sentinel to indicate end of input
    - wordcount_queue, multiprocessing queue : (word,count) dictionaries are put in the queue, and end of input is indicated with a None
    - batch_size, int : size of batches to process

    Returns: None
    """
    while True:
        batch = []
        for _ in range(batch_size):
            filename = filename_queue.get()
            if filename is None:
                filename_queue.put(None)
                break
            batch.append(filename)

        if not batch:
            break

        counter = Counter()
        for filename in batch:
            text = get_file(filename)
            words = re.findall(r'\b\w+\b', text.lower())
            counter.update(words)

        wordcount_queue.put(dict(counter))

        if filename is None:
            break

    wordcount_queue.put(None)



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



def merge_counts(out_queue, wordcount_queue, num_workers):
    """
    Merges the counts from the queue into a final dictionary.
    Quits when num_workers Nones have been encountered.

    Parameters:
    - out_queue: queue to return results (final_counts, top10, checksum)
    - wordcount_queue: queue of word count dictionaries
    - num_workers: number of worker processes (how many Nones to expect)

    Returns: None
    """
    final_counts = {}
    finished = 0

    while finished < num_workers:
        item = wordcount_queue.get()
        if item is None:
            finished += 1
            continue
        for word, count in item.items():
            final_counts[word] = final_counts.get(word, 0) + count

    # Send the final outputs
    out_queue.put(final_counts)
    out_queue.put(get_top10(final_counts))
    out_queue.put(compute_checksum(final_counts))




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

    parser = argparse.ArgumentParser(description='Counts words of all the text files in the given directory')
    parser.add_argument('-w', '--num-workers', help='Number of workers', default=1, type=int)
    parser.add_argument('-b', '--batch-size', help='Batch size', default=1, type=int)
    parser.add_argument('path', help='Path that contains text files')
    args = parser.parse_args()

    path = args.path

    if not os.path.isdir(path):
        sys.stderr.write(f'{sys.argv[0]}: ERROR: `{path}\' is not a valid directory!\n')
        quit(1)

    num_workers = args.num_workers
    if num_workers < 1:
        sys.stderr.write(f'{sys.argv[0]}: ERROR: Number of workers must be positive (got {num_workers})!\n')
        quit(1)

    batch_size = args.batch_size
    if batch_size < 1:
        sys.stderr.write(f'{sys.argv[0]}: ERROR: Batch size must be positive (got {batch_size})!\n')
        quit(1)
    
    # construct workers and queues
    filename_queue = mp.Queue()
    wordcount_queue = mp.Queue()
    out_queue = mp.Queue()
    
    workers = []
    for _ in range(num_workers):
        worker = mp.Process(target=count_words_in_file, args=(filename_queue, wordcount_queue, batch_size))
        workers.append(worker)
        worker.start()

    # Start the merger process
    merger = mp.Process(target=merge_counts, args=(out_queue, wordcount_queue, num_workers))
    merger.start()

    # Feed filenames into the filename_queue
    filenames = get_filenames(path)
    for filename in filenames:
        filename_queue.put(filename)

    # Signal the workers to stop
    for _ in range(num_workers):
        filename_queue.put(None)

    # Wait for results from the merger
    final_counts = out_queue.get()
    top10 = out_queue.get()

    print("Top 10 most common words:")
    for word, count in top10:
        print(f"{word}: {count}")

    checksum = out_queue.get()
    print(f"Checksum: {checksum}")

    # Wait for all worker processes to finish
    for worker in workers:
        worker.join()

    # Wait for the merger process to finish
    merger.join()   

    # construct a special merger process
    # put filenames into the input queue
    # workers then put dictionaries for the merger
    # the merger shall return the checksum and top 10 through the out queue
    
    