# Hardware emulation

This directory contains the NCCL/MPI microbenchmark and analysis used for the paper's 8-GPU hardware-emulation results. Each MPI rank controls one GPU. For a given permutation, every rank sends one chunk to its destination and receives one chunk from the rank mapped to it. Measurements for the distance-1, distance-2, and distance-4 permutations are combined to emulate the steps of Recursive Doubling schedules.

## Overview

This directory has two parts:

1. **Collecting measurements** (build and run the benchmark). This needs the 8-GPU testbed described below and runs **on the host, outside Docker**.
2. **Generating plots** from the measurement CSV files. This needs only Python, and runs **inside the Harvest Docker container**. The CSV files used in the paper are included in this directory, so you can reproduce the plots without the testbed.

## Requirements

Collecting measurements (on the host):

- Eight CUDA-capable GPUs reachable through MPI
- Eight network cards corresponding to eight GPUs (routing as described in the paper)
- CUDA and `nvcc`
- NCCL, with `NCCL_HOME` set to its installation directory
- An MPI implementation providing `mpicxx` and `mpirun`
- `nswrap.sh` (included in this directory)
	- A launcher wrapper that exports the per-rank NCCL/NVSHMEM configuration and runs the rest of the command. `alpha-beta.sh` and `run_emu.sh` call it automatically. Set `NSWRAP=/path/to/script` to use a different wrapper. It must be present at the same path on every host listed in the `hostfile`.

Generating plots (in the Harvest Docker container):

- The Harvest Docker container already includes Python with `numpy`, `pandas`, `matplotlib`, and `seaborn`.

The `hostfile` describes the eight hosts. Replace its addresses, or set `HOSTFILE` to a different MPI hostfile. Set `NP` if the MPI process count is not eight; the experiment's permutations are written for eight ranks and must also be changed for another
size.

## Build

From this directory, run:

```bash
export NCCL_HOME=/path/to/nccl
./compile.sh
```
This creates `static_emu_new` executable.

## Configure the BlueField-3 DPUs

Before collecting measurements, each BlueField-3 DPU must be configured: first switch it to hardware-offloaded OVS, then install the OVS forwarding rules. The scripts are in [`bluefield-nic-setup-scripts/`](bluefield-nic-setup-scripts/).

> **Important: run these scripts on the BlueField-3 DPU, not on the host operating system.**
> They configure the DPU's own Open vSwitch (OVS) and e-switch, and refer to bridges (`ovsbr1`, `ovsbr2`) and ports (`p0`, `p1`, `pf0hpf`, `pf1hpf`) that exist only on the DPU's Arm OS. Run on the host, they will fail or configure nothing. Log in to the DPU (for example over SSH) and run them there.

### Step 1: Enable hardware offload

On every DPU, run:

```bash
bash hw-offload.sh
```

This script enables OVS hardware offload (`hw-offload=true`, `tc-policy=skip_sw`), prints the resulting OVS configuration, and sets both e-switch functions of the DPU (`pci/0000:03:00.0` and `pci/0000:03:00.1`) to `switchdev` mode. If your DPU's PCI addresses differ, edit them in the script first (`lspci | grep -i mellanox` lists them).

### Step 2: Install the OVS forwarding rules

Then, on each DPU, run the script for the partitions that DPU serves:

| Script | Partitions it configures |
| --- | --- |
| `add-ovs-rules-01.sh` | 0 and 1 |
| `add-ovs-rules-23.sh` | 2 and 3 |
| `add-ovs-rules-45.sh` | 4 and 5 |
| `add-ovs-rules-67.sh` | 6 and 7 |

```bash
# on the DPU that serves partitions 0 and 1
bash add-ovs-rules-01.sh
```

This sets up the nics to forward traffic

## Collect measurements

Measure one-hop communication over the full message-size range for the
$\alpha$--$\beta$ fit:

```bash
./alpha-beta.sh
```

This writes `alpha-beta.csv`. Measure the three Recursive Doubling permutations and the chunk sizes needed by the emulated schedules with:

```bash
./run_emu.sh
```

This writes `static_results.csv`. Both drivers accept optional environment overrides:

```bash
HOSTFILE=/path/to/hostfile NP=8 ./run_emu.sh
```

The CSV files contain the measurements used for the paper, so copy them before rerunning an experiment if the original results must be retained. Times in these files are milliseconds.

## Generate plots

Start the Harvest Docker container by following the build and run steps in the [root README](../README.md#docker-setup). Then, inside the container, run:

```bash
cd /app/hardware-emulation
python3 plot.py
```

No GPUs or additional Python setup are needed.

### Output

By default, the script reads `alpha-beta.csv` and `static_results.csv` from this directory and writes PDFs to `hardware-emulation/plots/`.

| Paper figure | Generated file | Description |
| --- | --- | --- |
| Figure 6(a) | `emu-bvn.pdf` | BvN schedule divided by Harvest |
| Figure 6(b) | `emu-static.pdf` | Static ring divided by Harvest |
| Figure 6(c) | `emu-best.pdf` | Best of BvN and static divided by Harvest |
| Figure 7 | `alpha-beta.pdf` | Measured one-hop time and the fitted $\alpha$--$\beta$ model |
| Figure 9(a) | `emu-bestringrd.pdf` | Best among Ring and RD divided by Harvest with RD |
| Figure 12(a) | `emu-ring.pdf` | Static Ring with RD divided by Harvest with RD |
| Figure 12(b) | `emu-revring.pdf` | Harvest with RD divided by static ring with ring algorithm |
| Figure 12(c) | `emu-bestringrd.pdf` | Best among static Ring with Ring/RD divided by Harvest with RD |

`plot.py` also generates `bandwidth-measurement.pdf`, which reports effective bandwidth but is not included in the paper. Figure 6(d), comes from the numerical synthesis workflow in `synthesis/run-figure6d.sh`, not from this directory.

## Files

- `static_emu_new.cu`: NCCL permutation microbenchmark
- `compile.sh`: builds the benchmark
- `alpha-beta.sh`: collects one-hop calibration measurements
- `run_emu.sh`: collects Recursive Doubling permutation measurements
- `plot.py`: fits the cost model and creates the emulation plots
- `hostfile`: MPI hosts used by the original testbed
- `bluefield-nic-setup-scripts/hw-offload.sh`: enables OVS hardware offload and switchdev mode (run on the BlueField-3 DPUs, not on the host)
- `bluefield-nic-setup-scripts/add-ovs-rules-*.sh`: OVS forwarding rules (run on the BlueField-3 DPUs, not on the host)
- `nswrap.sh`: launcher wrapper that sets the per-rank NCCL/NVSHMEM environment
- `alpha-beta.csv`: cost model measurements used by the paper
- `static_results.csv`: schedule measurements used by the paper