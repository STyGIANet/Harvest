# Reproducing Timing Experiments

This repository contains scripts and CUDA programs to reproduce the timing results reported for two key experiments:

1. **Synchronization Latency Experiment** (Master/Workers on two GPUs)
2. **Dynamic Programming Timing Experiment** (Harvest DP for recursive doubling)

The steps below describe how to run each experiment end-to-end, from compilation to figure generation.

| Paper figure | Experiment | Generated file |
| --- | --- | --- |
| Figure 10 | Dynamic Programming Timing | `dp_schedule_boxplot.pdf` |
| Figure 11 | Synchronization Latency | `figure3_synchronization_latency.pdf` |

>**Our results are included.** We have added the measurements from our own runs, `dp_schedule_corrected_experiment_results.csv` (Figure 10) and `p2p_master_worker_times.csv` (Figure 11). If compute resources are unavailable, then you can skip the experiments and go straight to the plotting step of each experiment (`python3 dp_schedule_plot_boxPlot.py` and `python3 sync_latency_figure.py` in the Docker container).
---

## Prerequisites

The experiments are split between two environments:

* **On the host:** the CUDA steps (compiling and running the experiments)
* **In the Harvest Docker container:** the plotting scripts

You need on the host:

* **At least two physical NVIDIA GPUs** for Experiment 1 (Experiment 2 runs on one GPU)
* An NVIDIA driver and the **CUDA toolkit**, with `nvcc` on your `PATH`

### Step 0a: Check the CUDA setup

Make sure the NVIDIA driver and CUDA toolkit are correctly installed and compatible, and that CUDA is available in your environment (e.g., `nvcc --version` and `nvidia-smi` both work).

### Step 0b: Set up the plotting environment

Build the Harvest Docker image and start the container by following the [root README](../README.md#docker-setup). It already includes Python, LaTeX, and the pinned plotting packages. Inside the container, plotting commands are run from `/app/compute-sync`.

The CUDA commands below run on the host from the `compute-sync` folder. The plotting commands run in the Docker container.

---

## Experiment 1: Synchronization Latency Experiment

This experiment measures **master/worker synchronization latency** on two physical GPUs.

* One GPU acts as a **master**
* The second GPU launches up to **256 logical workers (threads)**
* The number of logical workers is varied in **powers of two**

### What the experiment does

* For each logical worker count:

  * The experiment is repeated **10 times** (to capture variability)
  * Within each trial, the CUDA code performs **100 warm-up / steady-state repetitions**
  * The reported result is the **average latency in microseconds**
* This design ensures stable, steady-state timing measurements

### Step 1: Run the experiment

```bash
bash run_p2p_exp.sh
```

This script:

* Compiles the required CUDA program
* Runs the master/worker synchronization experiment
* Collects timing results across all configurations

### Output

After completion, the script generates the following CSV file:

```text
p2p_master_worker_times.csv
```

This file contains the synchronization latency results and serves as input to the plotting script.

### Step 2: Generate the figure

In the Docker container (from `/app/compute-sync`), run the Python plotting script:

```bash
python3 sync_latency_figure.py
```

### Result

The script generates the following figure in the same directory:

```text
figure3_synchronization_latency.pdf
```

This is **Figure 11** of the paper.

---

## Experiment 2: Dynamic Programming Timing Experiment

This experiment measures the runtime of the **Harvest dynamic programming algorithm** for **1-D recursive doubling**.

### What the experiment does

* The CUDA implementation runs experiments for up to **1024 nodes**
* For each node count:

  * The experiment is repeated **10 times**
  * The resulting distribution is used to construct a **box plot**

### Step 1: Run the experiments

```bash
bash dp_schedule_corrected_run_experiments.sh
```

This script:

* Compiles the dynamic programming CUDA code
* Executes the DP algorithm across all node counts
* Aggregates timing results across repeated trials

### Output

Upon completion, the script produces the following CSV file:

```text
dp_schedule_corrected_experiment_results.csv
```

This file contains all timing measurements required for plotting.

### Step 2: Generate the box plot

In the Docker container (from `/app/compute-sync`), run the Python plotting script:

```bash
python3 dp_schedule_plot_boxPlot.py
```

### Result

The script generates the final figure:

```text
dp_schedule_boxplot.pdf
```

This is **Figure 10** of the paper.

---

## Notes

* All bash scripts are self-contained and handle compilation automatically
* If you modify CUDA versions or drivers, ensure consistency between `nvcc` and the runtime driver
* Generated CSV files can be reused to regenerate figures without rerunning experiments

---

If you encounter issues or want to extend these experiments (e.g., different GPU counts or repetition factors), the bash scripts are the best place to start.
