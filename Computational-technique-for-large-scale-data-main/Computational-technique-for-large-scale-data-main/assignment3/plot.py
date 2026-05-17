import matplotlib.pyplot as plt

cores  = [1, 2, 4, 8, 16, 32]
running_times  = [
    0.5,
    0.21,
    0.22,
    0.22,
    0.21,
    0.23,
]

# Compute empirical speed‑up
single_core = running_times[0]
speedup = [single_core / t for t in running_times]


plt.plot(cores, speedup, marker='o')
plt.xlabel('Number of cores')
plt.ylabel('Empirical speed‑up')
plt.title('Scalability on 10M dataset')
plt.show()

