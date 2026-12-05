# Harvest

This repository contains the code and scripts required to reproduce the experimental results presented in the SIGCOMM 2026 paper [Harvest: Adaptive Photonic Switching Schedules for Collective Communication in Scale-up Domains](https://dl.acm.org/doi/abs/10.1145/3789240.3829166).

The repository includes:

* Harvest topology synthesizer
* Harvest optical circuit switched network simulator built on top of ns3
* A collective synthesizer
* The ASTRA-sim distributed machine learning system simulator
* Scripts for reproducing paper results

## Repository Setup

Clone the repository along with its submodules:

```bash
git clone --recurse-submodules git@github.com:STyGIANet/Harvest.git
cd Harvest
```
If you cloned it without the `--recurse-submodules` flag, then please run the following command:
```
git submodule update --init --recursive
```

## Docker Setup

Most experiments run inside a Docker container. The image includes the ASTRA-sim and ns-3 build dependencies, Gurobi, Python with the plotting packages, and LaTeX. Only the CUDA experiments run outside Docker, on the host.

#### Docker
Before starting, please make sure to install [Docker](https://docs.docker.com/engine/install/ubuntu/) on your machine.
#### Gurobi License Setup
The Docker image includes the Gurobi setup, so please also be sure to obtain a [Gurobi](https://www.gurobi.com/) license.
We have used the free academic license for our experiments.

Please rename the license file to `gurobi.lic` and place it in the Harvest base directory before continuing.

##### Note on gurobi license:
If a Gurobi license cannot be obtained, you may comment out **lines 88–103** in the `Dockerfile`, which contain the Gurobi setup. The `synthesis` experiments need Gurobi, but the `astra-sim` simulations do not.

All required topology files are provided in:

```text
Harvest/astra-sim/acad/reconfigurable-topologies
```

Therefore, even without access to a Gurobi license, you can still run the simulations using the provided topology files.

#### Build and run the container
Build the Docker image, then run the container with the current host directory mounted to Docker's internal /app directory:
```bash
docker build --no-cache -t harvest:latest -f Dockerfile .
docker run -it -v $(pwd):/app harvest:latest bash
```
The build downloads and compiles several dependencies and takes a while. Inside the container, the repository is available at `/app`.

## Experiments

Each folder has its own README with step-by-step instructions. Follow the README of the experiment you want to reproduce:

| Folder | Reproduces | Where it runs |
| --- | --- | --- |
| [`astra-sim`](astra-sim/README.md) (main) | Network simulation, Figures 5, 9(b), and 13 | Docker container |
| [`synthesis`](synthesis/README.md) | Topology synthesis and numerical evaluation, Figures 6(d), 8, 14, and 15 | Docker container |
| [`hardware-emulation`](hardware-emulation/README.md) | Hardware experiments, Figures 6, 7, 9(a), and 12 | Measurements: host with the 8-GPU testbed. Plots: Docker container |
| [`compute-sync`](compute-sync/README.md) | Synchronization experiments, Figures 10 and 11 | CUDA experiments: host with NVIDIA GPUs. Plots: Docker container |
