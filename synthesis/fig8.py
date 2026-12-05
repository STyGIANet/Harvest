#!/usr/bin/env python3
"""
Figure 8: multi-port all-to-all, 3-D surface of Static / Harvest cost. Run by run-figure8.sh.
"""

import numpy as np
import json

COLL_DIR="collectives/"
TOPO_DIR="topologies/"
DUMP_DIR="dump/"

# Reconfiguration delays swept (ns); the largest value is the static baseline
ALPHARS=[10, 100, 1000, 10000, 100000, 1000000, 100000000]
MESSAGE_SIZES=[1024, 4096, 16384, 65536, 262144, 1048576, 4194304, 16777216, 67108864, 268435456]
MESSAGE_NAMES=["1KB", "4KB", "16KB", "64KB", "256KB", "1MB", "4MB", "16MB", "64MB", "256MB"]

LOGGING=0
RELAXATION=0

# Experiment parameters (bandwidth, alpha, delta)
BANDWIDTHS=[800]
ALPHAS=[500]
DELTAS=[500]
RD=0


import sys

# Pass --from-csv to skip reading the synthesized schedule JSONs and plot from numerical-results-merged.csv instead
FROM_CSV = "--from-csv" in sys.argv

# Parse synthesis results: ALG N P MSG BW ALPHA DELTA ALPHA_R RELAXATION cost num_reconfigs
if not FROM_CSV:
	out = open("numerical-results-fig8.csv", "w")
	PORTS=[1, 2, 3, 4, 8]
	NODES=[16, 8]
	ALGS=["all-to-all-nd"]

	# All-to-all: 8 and 16 nodes, ports 1-8
	for N in NODES:
		for BANDWIDTH in BANDWIDTHS:
			for ALPHA, DELTA in zip(ALPHAS, DELTAS):
				for ALPHA_R in ALPHARS:
					for P in PORTS:
						if N==P:
							continue
						for ALG in ALGS:
							for IDX in range(len(MESSAGE_SIZES)):

								MESSAGE_SIZE=MESSAGE_SIZES[IDX]
								MESSAGE_NAME=MESSAGE_NAMES[IDX]

								COLLECTIVE_FILE = COLL_DIR + f"collective-{ALG}-{N}-{P}-{MESSAGE_NAME}.json"
								OUTFILE= TOPO_DIR + f"harvest-{ALG}-{N}-{P}-{MESSAGE_NAME}-{BANDWIDTH}-{ALPHA}-{DELTA}-{ALPHA_R}-{RELAXATION}.json"
								DUMPFILE= DUMP_DIR + f"harvest-{ALG}-{N}-{P}-{MESSAGE_NAME}-{BANDWIDTH}-{ALPHA}-{DELTA}-{ALPHA_R}-{RELAXATION}.dump"
							
								with open(OUTFILE, "r") as f:
								    res = json.load(f)
								    cost = res["cost"]
								    num_of_reconfigs = res["num_of_reconfigs"]
								    print(ALG,N,P,MESSAGE_NAME,BANDWIDTH,ALPHA,DELTA,ALPHA_R,RELAXATION,cost,num_of_reconfigs, file=out)


	out.close()

import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import matplotlib
import matplotlib.colors as mcolors
import matplotlib.ticker as mticker
from mpl_toolkits.mplot3d import Axes3D
from matplotlib.patches import Patch
import matplotlib.cm as cm
import os


# Load the parsed results
df = pd.read_csv("numerical-results-merged.csv" if FROM_CSV else "numerical-results-fig8.csv", delimiter=" ", dtype={"n": str}, usecols=[0, 1, 2, 3, 4, 5, 6, 7, 9, 10], names=[
                 "alg", "n", "ports", "msgname", "bw", "alpha", "delta", "alphar", "cost", "numreconfig"])

# Output directory for the plots
plotsdir="plots/"
os.makedirs(plotsdir, exist_ok=True)


MESSAGE_SIZES = [1024, 4096, 16384, 65536, 262144, 1048576,
    4194304, 16777216, 67108864, 268435456]
MESSAGE_NAMES = ["1KB", "4KB", "16KB", "64KB", "256KB",
    "1MB", "4MB", "16MB", "64MB", "256MB"]
ALPHARS = [10, 100, 1000, 10000, 100000, 1000000]
ALPHAR_NAMES = [r'$10$ns', r'$100$ns', r'$1\mu$s',
    r'$10\mu$s', r'$100\mu$s', r'$1$ms']


# White-to-dark-gray colormap for the heatmaps
cmap = mcolors.LinearSegmentedColormap.from_list(
        "CustomGrayMap",
        [
            (0.0, "white"),
            (0.01, "#d9d9d9"),
            (0.2, "#969696"),
            (1.0, "#252525")
        ]
    )

# Plot parameters; STATIC is the static-topology baseline reconfiguration delay
ALPHA = 500
DELTA = 500
STATIC = 100000000

NUM_PORTS = [1, 2, 3, 4, 8]
NODES = ["16", "8"]

matplotlib.rcParams.update({'font.size': 18})

# cube[port index, message size, reconfiguration delay] = Static / Harvest
cube = np.zeros((len(NUM_PORTS), len(MESSAGE_NAMES), len(ALPHARS)))

for pidx, PORTS in enumerate(NUM_PORTS):
    for N in NODES:
        if str(N) == str(PORTS):
            continue

        a2a = df[
            (df["alg"] == "all-to-all-nd") &
            (df["ports"] == PORTS) &
            (df["alpha"] == ALPHA) &
            (df["delta"] == DELTA) &
            (df["n"] == N)
        ]

        if a2a.empty:
            continue

        arr = np.zeros((len(MESSAGE_NAMES), len(ALPHARS)))

        for i in range(len(MESSAGE_NAMES)):
            static_rows = a2a[
                (a2a["msgname"] == MESSAGE_NAMES[i]) &
                (a2a["alphar"] == STATIC)
            ]["cost"]

            if static_rows.empty:
                continue

            STATICCOST = static_rows.max()

            for j in range(len(ALPHARS)):
                rows = a2a[
                    (a2a["msgname"] == MESSAGE_NAMES[i]) &
                    (a2a["alphar"] == ALPHARS[j])
                ]["cost"]

                if rows.empty:
                    continue

                arr[i, j] = STATICCOST / rows.iloc[0]

        cube[pidx] = arr
# One 3-D surface per port count
X, Y = np.meshgrid(range(len(ALPHARS)), range(len(MESSAGE_NAMES)))

fig = plt.figure(figsize=(14,10))
ax = fig.add_subplot(111, projection='3d')

cmap = matplotlib.colormaps["inferno"].resampled(len(NUM_PORTS))
colors = [cmap(i) for i in range(len(NUM_PORTS))]

for pidx, PORTS in enumerate(NUM_PORTS):
    Z = cube[pidx]

    ax.plot_surface(
        X, Y, Z,
        alpha=0.6,
        color=colors[pidx]
    )

ax.set_xticks(range(len(ALPHARS)))
ax.set_xticklabels(ALPHAR_NAMES)
ax.set_yticks(range(len(MESSAGE_NAMES)))
ax.set_yticklabels(MESSAGE_NAMES,rotation=-20)

ax.set_xlabel("\n\nReconfiguration delay")
ax.set_ylabel("\n\n\nMessage size")
ax.set_zlabel("\nStatic / Harvest")

ax.view_init(elev=25, azim=-55)

handles = [
    Patch(facecolor=colors[pidx],label=f"Ports = {PORTS}", alpha=0.6)
    for pidx, PORTS in enumerate(NUM_PORTS)
]

ax.legend(
    handles=handles,
    loc='upper left',
    bbox_to_anchor=(0.02, 0.98)
)


# Save the figure
fig.savefig(plotsdir+"all-to-all-nd-3d.pdf",bbox_inches='tight',pad_inches=0.5)
