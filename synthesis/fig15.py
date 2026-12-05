#!/usr/bin/env python3
"""
Figure 15: Bruck r4 all-gather / all-to-all and binomial / binary broadcast on 64 nodes; Static, BvN and Best heatmaps. Run by run-figure15.sh.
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
	out = open("numerical-results-fig15.csv", "w")
	PORTS=[4]
	NODES=[64]
	ALGS=["bruckallgather-r4", "bruckalltoall-r4"]

	# Bruck r4 all-gather and all-to-all, 4 ports
	for N in NODES:
		for BANDWIDTH in BANDWIDTHS:
			for ALPHA, DELTA in zip(ALPHAS, DELTAS):
				for ALPHA_R in ALPHARS:
					for P in PORTS:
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


	NODES=[64]
	PORTS=[1]
	ALGS=["binomial-broadcast", "binary-broadcast"]

	# Binomial and binary broadcast, 1 port
	for N in NODES:
		for BANDWIDTH in BANDWIDTHS:
			for ALPHA, DELTA in zip(ALPHAS, DELTAS):
				for ALPHA_R in ALPHARS:
					for P in PORTS:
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
df = pd.read_csv("numerical-results-merged.csv" if FROM_CSV else "numerical-results-fig15.csv", delimiter=" ", dtype={"n": str}, usecols=[0, 1, 2, 3, 4, 5, 6, 7, 9, 10], names=[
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
matplotlib.rcParams.update({'font.size': 36})


# Bruck r4 all-gather (Figure 15 b,f,j)
ALPHA = 500
DELTA = 500
STATIC = 100000000
BVN = 10

NUM_PORTS = [4]
NODES = ["64"]


for PORTS in NUM_PORTS:
    for N in NODES:
        if str(N) == str(PORTS):
            continue
        dat = df[(df["alg"] == "bruckallgather-r4") & (df["ports"] == PORTS) &
                  (df["alpha"] == ALPHA) & (df["delta"] == DELTA) & (df["n"] == N)]
        print(dat["numreconfig"])
        
        arr = np.zeros((len(MESSAGE_NAMES),len(ALPHARS)))
        arr1 = np.zeros((len(MESSAGE_NAMES),len(ALPHARS)))
        arr2 = np.zeros((len(MESSAGE_NAMES),len(ALPHARS)))
        
        for i in range(len(MESSAGE_SIZES)):
            STATICCOST=list(dat[(dat["msgname"]==MESSAGE_NAMES[i])&(dat["alphar"]==STATIC)]["cost"])
            BVNCOST=list(dat[(dat["msgname"]==MESSAGE_NAMES[i])&(dat["alphar"]==BVN)]["cost"])
            if (len(STATICCOST)==0):
                continue
            STATICCOST=max(STATICCOST)
            BVNCOST=max(BVNCOST)
            for j in range(len(ALPHARS)):
                arr[i][j] = STATICCOST/dat[(dat["msgname"]==MESSAGE_NAMES[i])&(dat["alphar"]==ALPHARS[j])]["cost"].iloc[0]
                arr1[i][j] = (BVNCOST+np.log2(int(N))*2*ALPHARS[j])/dat[(dat["msgname"]==MESSAGE_NAMES[i])&(dat["alphar"]==ALPHARS[j])]["cost"].iloc[0]
                arr2[i][j] = min([BVNCOST+np.log2(int(N))*2*ALPHARS[j], STATICCOST])/dat[(dat["msgname"]==MESSAGE_NAMES[i])&(dat["alphar"]==ALPHARS[j])]["cost"].iloc[0]
                print(arr1[i][j],ALPHARS[j])
        
        # Static / Harvest heatmap
        fig, ax = plt.subplots(1,1,figsize=(10, 8))
        local_max = np.max(arr)
        vmax = local_max if local_max > 1 else 1.05
        norm = mcolors.Normalize(vmin=1, vmax=vmax)
        ax = sns.heatmap(arr, cmap=cmap, norm=norm, cbar_kws={'label': f'Static / Harvest'})
        cbar = ax.collections[0].colorbar
        cbar.ax.yaxis.set_major_formatter(mticker.FormatStrFormatter('%.1f'))
        ax.set_xticklabels(ALPHAR_NAMES,rotation=45,ha='right')
        ax.set_yticklabels(MESSAGE_NAMES,rotation=15)
        ax.set_xlabel("Reconfiguration delay")
        ax.set_ylabel("Message size")
        fig.tight_layout()
        fig.savefig(plotsdir+f'{list(dat["alg"])[0]}-static-{N}-{PORTS}.pdf')
        
        # BvN / Harvest heatmap
        fig1, ax1 = plt.subplots(1,1,figsize=(10, 8))
        local_max = np.max(arr1)
        vmax = local_max if local_max > 1 else 1.05
        norm = mcolors.LogNorm(vmin=1, vmax=vmax)
        ax1 = sns.heatmap(arr1, cmap=cmap, norm=norm, cbar_kws={'label': f'BvN / Harvest'})
        cbar = ax1.collections[0].colorbar
        cbar.ax.yaxis.set_major_formatter(mticker.FormatStrFormatter('%.0f'))
        ax1.set_xticklabels(ALPHAR_NAMES,rotation=45,ha='right')
        ax1.set_yticklabels(MESSAGE_NAMES,rotation=15)
        ax1.set_xlabel("Reconfiguration delay")
        ax1.set_ylabel("Message size")
        fig1.tight_layout()
        fig1.savefig(plotsdir+f'{list(dat["alg"])[0]}-BvN-{N}-{PORTS}.pdf')

        # Best / Harvest heatmap
        fig2, ax2 = plt.subplots(1,1,figsize=(10, 8))
        local_max = np.max(arr2)
        vmax = local_max if local_max > 1 else 1.05
        norm = mcolors.Normalize(vmin=1, vmax=vmax)
        ax2 = sns.heatmap(arr2, cmap=cmap, norm=norm, cbar_kws={'label': f'Best / Harvest'})
        cbar = ax2.collections[0].colorbar
        cbar.ax.yaxis.set_major_formatter(mticker.FormatStrFormatter('%.1f'))
        ax2.set_xticklabels(ALPHAR_NAMES,rotation=45,ha='right')
        ax2.set_yticklabels(MESSAGE_NAMES,rotation=15)
        ax2.set_xlabel("Reconfiguration delay")
        ax2.set_ylabel("Message size")
        fig2.tight_layout()
        fig2.savefig(plotsdir+f'{list(dat["alg"])[0]}-Best-{N}-{PORTS}.pdf')


# Bruck r4 all-to-all (Figure 15 a,e,i)
ALPHA = 500
DELTA = 500
STATIC = 100000000
BVN = 10

NUM_PORTS = [4]
NODES = ["64"]


for PORTS in NUM_PORTS:
    for N in NODES:
        if str(N) == str(PORTS):
            continue
        dat = df[(df["alg"] == "bruckalltoall-r4") & (df["ports"] == PORTS) &
                  (df["alpha"] == ALPHA) & (df["delta"] == DELTA) & (df["n"] == N)]
        print(dat["numreconfig"])
        
        arr = np.zeros((len(MESSAGE_NAMES),len(ALPHARS)))
        arr1 = np.zeros((len(MESSAGE_NAMES),len(ALPHARS)))
        arr2 = np.zeros((len(MESSAGE_NAMES),len(ALPHARS)))
        
        for i in range(len(MESSAGE_SIZES)):
            STATICCOST=list(dat[(dat["msgname"]==MESSAGE_NAMES[i])&(dat["alphar"]==STATIC)]["cost"])
            BVNCOST=list(dat[(dat["msgname"]==MESSAGE_NAMES[i])&(dat["alphar"]==BVN)]["cost"])
            if (len(STATICCOST)==0):
                continue
            STATICCOST=max(STATICCOST)
            BVNCOST=max(BVNCOST)
            for j in range(len(ALPHARS)):
                arr[i][j] = STATICCOST/dat[(dat["msgname"]==MESSAGE_NAMES[i])&(dat["alphar"]==ALPHARS[j])]["cost"].iloc[0]
                arr1[i][j] = (BVNCOST+np.log2(int(N))*2*ALPHARS[j])/dat[(dat["msgname"]==MESSAGE_NAMES[i])&(dat["alphar"]==ALPHARS[j])]["cost"].iloc[0]
                arr2[i][j] = min([BVNCOST+np.log2(int(N))*2*ALPHARS[j], STATICCOST])/dat[(dat["msgname"]==MESSAGE_NAMES[i])&(dat["alphar"]==ALPHARS[j])]["cost"].iloc[0]
                print(arr1[i][j],ALPHARS[j])
        
        # Static / Harvest heatmap
        fig, ax = plt.subplots(1,1,figsize=(10, 8))
        local_max = np.max(arr)
        vmax = local_max if local_max > 1 else 1.05
        norm = mcolors.Normalize(vmin=1, vmax=vmax)
        ax = sns.heatmap(arr, cmap=cmap, norm=norm, cbar_kws={'label': f'Static / Harvest'})
        cbar = ax.collections[0].colorbar
        cbar.ax.yaxis.set_major_formatter(mticker.FormatStrFormatter('%.1f'))
        ax.set_xticklabels(ALPHAR_NAMES,rotation=45,ha='right')
        ax.set_yticklabels(MESSAGE_NAMES,rotation=20)
        ax.set_xlabel("Reconfiguration delay")
        ax.set_ylabel("Message size")
        fig.tight_layout()
        fig.savefig(plotsdir+f'{list(dat["alg"])[0]}-static-{N}-{PORTS}.pdf')
        
        # BvN / Harvest heatmap
        fig1, ax1 = plt.subplots(1,1,figsize=(10, 8))
        local_max = np.max(arr1)
        vmax = local_max if local_max > 1 else 1.05
        norm = mcolors.LogNorm(vmin=1, vmax=vmax)
        ax1 = sns.heatmap(arr1, cmap=cmap, norm=norm, cbar_kws={'label': f'BvN / Harvest'})
        cbar = ax1.collections[0].colorbar
        cbar.ax.yaxis.set_major_formatter(mticker.FormatStrFormatter('%.0f'))
        ax1.set_xticklabels(ALPHAR_NAMES,rotation=45,ha='right')
        ax1.set_yticklabels(MESSAGE_NAMES,rotation=20)
        ax1.set_xlabel("Reconfiguration delay")
        ax1.set_ylabel("Message size")
        fig1.tight_layout()
        fig1.savefig(plotsdir+f'{list(dat["alg"])[0]}-BvN-{N}-{PORTS}.pdf')

        # Best / Harvest heatmap
        fig2, ax2 = plt.subplots(1,1,figsize=(10, 8))
        local_max = np.max(arr2)
        vmax = local_max if local_max > 1 else 1.05
        norm = mcolors.Normalize(vmin=1, vmax=vmax)
        ax2 = sns.heatmap(arr2, cmap=cmap, norm=norm, cbar_kws={'label': f'Best / Harvest'})
        cbar = ax2.collections[0].colorbar
        cbar.ax.yaxis.set_major_formatter(mticker.FormatStrFormatter('%.1f'))
        ax2.set_xticklabels(ALPHAR_NAMES,rotation=45,ha='right')
        ax2.set_yticklabels(MESSAGE_NAMES,rotation=20)
        ax2.set_xlabel("Reconfiguration delay")
        ax2.set_ylabel("Message size")
        fig2.tight_layout()
        fig2.savefig(plotsdir+f'{list(dat["alg"])[0]}-Best-{N}-{PORTS}.pdf')


# Binomial broadcast (Figure 15 c,g,k)
ALPHA = 500
DELTA = 500
STATIC = 100000000
BVN = 10

NUM_PORTS = [1]
NODES = ["64"]


for PORTS in NUM_PORTS:
    for N in NODES:
        if str(N) == str(PORTS):
            continue
        dat = df[(df["alg"] == "binomial-broadcast") & (df["ports"] == PORTS) &
                  (df["alpha"] == ALPHA) & (df["delta"] == DELTA) & (df["n"] == N)]
        print(dat["numreconfig"])
        
        arr = np.zeros((len(MESSAGE_NAMES),len(ALPHARS)))
        arr1 = np.zeros((len(MESSAGE_NAMES),len(ALPHARS)))
        arr2 = np.zeros((len(MESSAGE_NAMES),len(ALPHARS)))
        
        for i in range(len(MESSAGE_SIZES)):
            STATICCOST=list(dat[(dat["msgname"]==MESSAGE_NAMES[i])&(dat["alphar"]==STATIC)]["cost"])
            BVNCOST=list(dat[(dat["msgname"]==MESSAGE_NAMES[i])&(dat["alphar"]==BVN)]["cost"])
            if (len(STATICCOST)==0):
                continue
            STATICCOST=max(STATICCOST)
            BVNCOST=max(BVNCOST)
            for j in range(len(ALPHARS)):
                arr[i][j] = STATICCOST/dat[(dat["msgname"]==MESSAGE_NAMES[i])&(dat["alphar"]==ALPHARS[j])]["cost"].iloc[0]
                arr1[i][j] = (BVNCOST+np.log2(int(N))*2*ALPHARS[j])/dat[(dat["msgname"]==MESSAGE_NAMES[i])&(dat["alphar"]==ALPHARS[j])]["cost"].iloc[0]
                arr2[i][j] = min([BVNCOST+np.log2(int(N))*2*ALPHARS[j], STATICCOST])/dat[(dat["msgname"]==MESSAGE_NAMES[i])&(dat["alphar"]==ALPHARS[j])]["cost"].iloc[0]
                print(arr1[i][j],ALPHARS[j])
        
        # Static / Harvest heatmap
        fig, ax = plt.subplots(1,1,figsize=(10, 8))
        local_max = np.max(arr)
        vmax = local_max if local_max > 1 else 1.05
        norm = mcolors.Normalize(vmin=1, vmax=vmax)
        ax = sns.heatmap(arr, cmap=cmap, norm=norm, cbar_kws={'label': f'Static / Harvest'})
        cbar = ax.collections[0].colorbar
        cbar.ax.yaxis.set_major_formatter(mticker.FormatStrFormatter('%.1f'))
        ax.set_xticklabels(ALPHAR_NAMES,rotation=45,ha='right')
        ax.set_yticklabels(MESSAGE_NAMES,rotation=20)
        ax.set_xlabel("Reconfiguration delay")
        ax.set_ylabel("Message size")
        fig.tight_layout()
        fig.savefig(plotsdir+f'{list(dat["alg"])[0]}-static-{N}-{PORTS}.pdf')
        
        # BvN / Harvest heatmap
        fig1, ax1 = plt.subplots(1,1,figsize=(10, 8))
        local_max = np.max(arr1)
        vmax = local_max if local_max > 1 else 1.05
        norm = mcolors.LogNorm(vmin=1, vmax=vmax)
        ax1 = sns.heatmap(arr1, cmap=cmap, norm=norm, cbar_kws={'label': f'BvN / Harvest'})
        cbar = ax1.collections[0].colorbar
        cbar.ax.yaxis.set_major_formatter(mticker.FormatStrFormatter('%.0f'))
        ax1.set_xticklabels(ALPHAR_NAMES,rotation=45,ha='right')
        ax1.set_yticklabels(MESSAGE_NAMES,rotation=20)
        ax1.set_xlabel("Reconfiguration delay")
        ax1.set_ylabel("Message size")
        fig1.tight_layout()
        fig1.savefig(plotsdir+f'{list(dat["alg"])[0]}-BvN-{N}-{PORTS}.pdf')

        # Best / Harvest heatmap
        fig2, ax2 = plt.subplots(1,1,figsize=(10, 8))
        local_max = np.max(arr2)
        vmax = local_max if local_max > 1 else 1.05
        norm = mcolors.Normalize(vmin=1, vmax=vmax)
        ax2 = sns.heatmap(arr2, cmap=cmap, norm=norm, cbar_kws={'label': f'Best / Harvest'})
        cbar = ax2.collections[0].colorbar
        cbar.ax.yaxis.set_major_formatter(mticker.FormatStrFormatter('%.1f'))
        ax2.set_xticklabels(ALPHAR_NAMES,rotation=45,ha='right')
        ax2.set_yticklabels(MESSAGE_NAMES,rotation=20)
        ax2.set_xlabel("Reconfiguration delay")
        ax2.set_ylabel("Message size")
        fig2.tight_layout()
        fig2.savefig(plotsdir+f'{list(dat["alg"])[0]}-Best-{N}-{PORTS}.pdf')


# Binary broadcast (Figure 15 d,h,l)
ALPHA = 500
DELTA = 500
STATIC = 100000000
BVN = 10

NUM_PORTS = [1]
NODES = ["64"]


for PORTS in NUM_PORTS:
    for N in NODES:
        if str(N) == str(PORTS):
            continue
        dat = df[(df["alg"] == "binary-broadcast") & (df["ports"] == PORTS) &
                  (df["alpha"] == ALPHA) & (df["delta"] == DELTA) & (df["n"] == N)]
        print(dat["numreconfig"])
        
        arr = np.zeros((len(MESSAGE_NAMES),len(ALPHARS)))
        arr1 = np.zeros((len(MESSAGE_NAMES),len(ALPHARS)))
        arr2 = np.zeros((len(MESSAGE_NAMES),len(ALPHARS)))
        
        for i in range(len(MESSAGE_SIZES)):
            STATICCOST=list(dat[(dat["msgname"]==MESSAGE_NAMES[i])&(dat["alphar"]==STATIC)]["cost"])
            BVNCOST=list(dat[(dat["msgname"]==MESSAGE_NAMES[i])&(dat["alphar"]==BVN)]["cost"])
            if (len(STATICCOST)==0):
                continue
            STATICCOST=max(STATICCOST)
            BVNCOST=max(BVNCOST)
            for j in range(len(ALPHARS)):
                arr[i][j] = STATICCOST/dat[(dat["msgname"]==MESSAGE_NAMES[i])&(dat["alphar"]==ALPHARS[j])]["cost"].iloc[0]
                arr1[i][j] = (BVNCOST+np.log2(int(N))*2*ALPHARS[j])/dat[(dat["msgname"]==MESSAGE_NAMES[i])&(dat["alphar"]==ALPHARS[j])]["cost"].iloc[0]
                arr2[i][j] = min([BVNCOST+np.log2(int(N))*2*ALPHARS[j], STATICCOST])/dat[(dat["msgname"]==MESSAGE_NAMES[i])&(dat["alphar"]==ALPHARS[j])]["cost"].iloc[0]
                print(arr1[i][j],ALPHARS[j])
        
        # Static / Harvest heatmap
        fig, ax = plt.subplots(1,1,figsize=(10, 8))
        local_max = np.max(arr)
        vmax = local_max if local_max > 1 else 1.05
        norm = mcolors.Normalize(vmin=1, vmax=vmax)
        ax = sns.heatmap(arr, cmap=cmap, norm=norm, cbar_kws={'label': f'Static / Harvest'})
        cbar = ax.collections[0].colorbar
        cbar.ax.yaxis.set_major_formatter(mticker.FormatStrFormatter('%.1f'))
        ax.set_xticklabels(ALPHAR_NAMES,rotation=45,ha='right')
        ax.set_yticklabels(MESSAGE_NAMES,rotation=20)
        ax.set_xlabel("Reconfiguration delay")
        ax.set_ylabel("Message size")
        fig.tight_layout()
        fig.savefig(plotsdir+f'{list(dat["alg"])[0]}-static-{N}-{PORTS}.pdf')
        
        # BvN / Harvest heatmap
        fig1, ax1 = plt.subplots(1,1,figsize=(10, 8))
        local_max = np.max(arr1)
        vmax = local_max if local_max > 1 else 1.05
        norm = mcolors.LogNorm(vmin=1, vmax=vmax)
        ax1 = sns.heatmap(arr1, cmap=cmap, norm=norm, cbar_kws={'label': f'BvN / Harvest'})
        cbar = ax1.collections[0].colorbar
        cbar.ax.yaxis.set_major_formatter(mticker.FormatStrFormatter('%.0f'))
        ax1.set_xticklabels(ALPHAR_NAMES,rotation=45,ha='right')
        ax1.set_yticklabels(MESSAGE_NAMES,rotation=20)
        ax1.set_xlabel("Reconfiguration delay")
        ax1.set_ylabel("Message size")
        fig1.tight_layout()
        fig1.savefig(plotsdir+f'{list(dat["alg"])[0]}-BvN-{N}-{PORTS}.pdf')

        # Best / Harvest heatmap
        fig2, ax2 = plt.subplots(1,1,figsize=(10, 8))
        local_max = np.max(arr2)
        vmax = local_max if local_max > 1 else 1.05
        norm = mcolors.Normalize(vmin=1, vmax=vmax)
        ax2 = sns.heatmap(arr2, cmap=cmap, norm=norm, cbar_kws={'label': f'Best / Harvest'})
        cbar = ax2.collections[0].colorbar
        cbar.ax.yaxis.set_major_formatter(mticker.FormatStrFormatter('%.1f'))
        ax2.set_xticklabels(ALPHAR_NAMES,rotation=45,ha='right')
        ax2.set_yticklabels(MESSAGE_NAMES,rotation=20)
        ax2.set_xlabel("Reconfiguration delay")
        ax2.set_ylabel("Message size")
        fig2.tight_layout()
        fig2.savefig(plotsdir+f'{list(dat["alg"])[0]}-Best-{N}-{PORTS}.pdf')
