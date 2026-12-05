#!/usr/bin/env python3
"""
Figure 6(d): numerical Static / BvN / Best speedup heatmaps for recursive-doubling
reduce-scatter on 8 nodes with the alpha-beta parameters measured on the emulation
testbed. Run by run-figure6d.sh.
"""

import json
import os

import numpy as np
import pandas as pd
import seaborn as sns
import matplotlib
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import matplotlib.ticker as mticker

COLL_DIR="collectives/"
TOPO_DIR="topologies/"
DUMP_DIR="dump/"

# Reconfiguration delays swept (ns). 10 ns is the BvN reference and 100000000 ns the static baseline
ALPHARS=[10, 1000, 10000, 100000, 1000000, 100000000]
MESSAGE_SIZES=[16384, 24576, 32768, 49152, 65536, 98304, 131072, 196608, 262144, 393216,
    524288, 786432, 1048576, 1572864, 2097152, 3145728, 4194304, 6291456, 8388608, 12582912,
    16777216, 25165824, 33554432, 50331648, 67108864, 100663296, 134217728, 201326592,
    268435456, 402653184, 536870912, 805306368, 1073741824, 2147483648, 4294967295]
MESSAGE_NAMES=["16KB", "24KB", "32KB", "48KB", "64KB", "96KB", "128KB", "192KB", "256KB", "384KB",
    "512KB", "768KB", "1MB", "1.5MB", "2MB", "3MB", "4MB", "6MB", "8MB", "12MB",
    "16MB", "24MB", "32MB", "48MB", "64MB", "96MB", "128MB", "192MB",
    "256MB", "384MB", "512MB", "768MB", "1GB", "2GB", "4GB"]

RELAXATION=0

# Parameters measured on the emulation testbed
BANDWIDTH=85
ALPHA=30320
DELTA=1

N=8
P=1
ALG="reduce-scatter-rd-nd"

import sys

# Pass --from-csv to skip reading the synthesized schedule JSONs and plot from numerical-results-merged.csv instead
FROM_CSV = "--from-csv" in sys.argv

# Parse synthesis results: ALG N P MSG BW ALPHA DELTA ALPHA_R RELAXATION cost num_reconfigs
if not FROM_CSV:
	with open("numerical-results-fig6d.csv", "w") as out:
		for ALPHA_R in ALPHARS:
			for MESSAGE_NAME in MESSAGE_NAMES:
				OUTFILE = TOPO_DIR + f"harvest-{ALG}-{N}-{P}-{MESSAGE_NAME}-{BANDWIDTH}-{ALPHA}-{DELTA}-{ALPHA_R}-{RELAXATION}.json"
				with open(OUTFILE, "r") as f:
					res = json.load(f)
				print(ALG,N,P,MESSAGE_NAME,BANDWIDTH,ALPHA,DELTA,ALPHA_R,RELAXATION,res["cost"],res["num_of_reconfigs"], file=out)

# Load the parsed results
df = pd.read_csv("numerical-results-merged.csv" if FROM_CSV else "numerical-results-fig6d.csv", delimiter=" ", dtype={"n": str}, usecols=[0, 1, 2, 3, 4, 5, 6, 7, 9, 10], names=[
                 "alg", "n", "ports", "msgname", "bw", "alpha", "delta", "alphar", "cost", "numreconfig"])

plotsdir="plots/"
os.makedirs(plotsdir, exist_ok=True)

# Plot axes: reconfiguration delays shown (the 10 ns and static runs are only used as baselines)
PLOT_ALPHARS = [1000, 10000, 100000, 1000000, 100000000]
ALPHAR_NAMES = [r'$1\mu$s', r'$10\mu$s', r'$100\mu$s', r'$1$ms', r'$10$ms']
STATIC = 100000000
BVN = 10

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

def fmt_bytes(n):
    n = float(n)
    if n < 1024:
        return f"{n:.0f} B"
    if n < 1024**2:
        return f"{n/1024:.0f} KB"
    if n < 1024**3:
        return f"{n/1024**2:.0f} MB"
    return f"{n/1024**3:.0f} GB"

matplotlib.rcParams.update({'font.size': 32})

dat = df[(df["alg"] == ALG) & (df["ports"] == P) &
         (df["alpha"] == ALPHA) & (df["delta"] == DELTA) & (df["n"] == str(N))]

# arr: Static / Harvest, arr1: BvN / Harvest, arr2: Best (min of Static and BvN) / Harvest
arr = np.zeros((len(MESSAGE_NAMES), len(PLOT_ALPHARS)))
arr1 = np.zeros((len(MESSAGE_NAMES), len(PLOT_ALPHARS)))
arr2 = np.zeros((len(MESSAGE_NAMES), len(PLOT_ALPHARS)))

for i in range(len(MESSAGE_NAMES)):
    rows = dat[dat["msgname"] == MESSAGE_NAMES[i]]
    STATICCOST = rows[rows["alphar"] == STATIC]["cost"].max()
    BVNCOST = rows[rows["alphar"] == BVN]["cost"].max()
    for j in range(len(PLOT_ALPHARS)):
        harvest = rows[rows["alphar"] == PLOT_ALPHARS[j]]["cost"].iloc[0]
        # BvN pays one reconfiguration per step: 2 * log2(N) steps
        bvn = BVNCOST + np.log2(N) * 2 * PLOT_ALPHARS[j]
        arr[i][j] = STATICCOST / harvest
        arr1[i][j] = bvn / harvest
        arr2[i][j] = min(bvn, STATICCOST) / harvest

# Show every 4th message size, plus the last
yticks = np.arange(0, len(MESSAGE_SIZES), 4)
if yticks[-1] != len(MESSAGE_SIZES) - 1:
    yticks = np.append(yticks, len(MESSAGE_SIZES) - 1)

def heatmap(data, label, norm, cbar_fmt, baseline):
    fig, ax = plt.subplots(1, 1, figsize=(10, 8))
    ax = sns.heatmap(data, cmap=cmap, norm=norm, cbar_kws={'label': label})
    cbar = ax.collections[0].colorbar
    cbar.ax.yaxis.set_major_formatter(mticker.FormatStrFormatter(cbar_fmt))
    ax.set_xticklabels(ALPHAR_NAMES, rotation=45, ha='right')
    ax.set_yticks([i + 0.5 for i in yticks])
    ax.set_yticklabels([fmt_bytes(MESSAGE_SIZES[i]) for i in yticks], rotation=25)
    ax.set_xlabel("Reconfiguration delay")
    ax.set_ylabel("Message size")
    fig.tight_layout()
    fig.savefig(plotsdir + f'{ALG}-{baseline}-{N}-{P}.pdf')

def vmax_of(data):
    local_max = np.max(data)
    return local_max if local_max > 1 else 1.05

heatmap(arr, 'Static / Harvest', mcolors.Normalize(vmin=1, vmax=vmax_of(arr)), '%.1f', 'static')
heatmap(arr1, 'BvN / Harvest', mcolors.LogNorm(vmin=1, vmax=vmax_of(arr1)), '%.0f', 'BvN')
heatmap(arr2, 'Best / Harvest', mcolors.Normalize(vmin=1, vmax=vmax_of(arr2)), '%.1f', 'Best')
