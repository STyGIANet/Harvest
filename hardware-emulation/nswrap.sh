#!/usr/bin/env bash

# Could be useful if we need to set anything specific to rank and world size
export RANK="${OMPI_COMM_WORLD_RANK:-${PMI_RANK:-0}}"
export WORLD_SIZE="${OMPI_COMM_WORLD_SIZE:-${PMI_SIZE:-1}}"
# avoid using rdmacm for connection setup
export UCX_SOCKADDR_TLS_PRIORITY=tcp,sockcm

# Our convention: Each NIC is given an IP address where the third octet represents PHY_IDX, numbered 0 to 7
# Modify LOCAL_IP and PHY_IDX below based on your setup.
LOCAL_IP=$(ip -4 -o addr show | awk '/bf_eth_/ {print $4}' | head -n1 | cut -d/ -f1)
PHY_IDX=$(echo "$LOCAL_IP" | awk -F. '{print $3}')
REAL_USER="${SUDO_USER:-$USER}"
export IDX=${PHY_IDX}
export GLOO_SOCKET_IFNAME=veth${PHY_IDX}-ns

NS="ns${PHY_IDX}"
GPU="${PHY_IDX}"

export NCCL_NET="IB"

# gid index selects infiniband, roce, or rocev2
export NCCL_IB_GID_INDEX=3

export NCCL_IB_DISABLE=0
export NCCL_SHM_DISABLE=0
export NCCL_P2P_DISABLE=0

export NCCL_PXN_DISABLE=1
export NCCL_NET_GDR_LEVEL=SYS

export NCCL_CHECKS_DISABLE=1
export NCCL_RUNTIME_CONNECT=0

export NCCL_MAX_NCHANNELS=1

export NCCL_P2P_NET_CHUNKSIZE=4194304
export NCCL_BUFFSIZE=140509184

export NCCL_SOCKET_IFNAME="bf_eth_${PHY_IDX}"
export NCCL_IB_HCA="=bf_roce_${PHY_IDX}"

export NVSHMEM_DISABLE_GDRCOPY=0
export NVSHMEM_BOOTSTRAP="MPI"
export NVSHMEM_IB_ADDR_FAMILY=AF_INET
export NVSHMEM_IB_ADDR_RANGE="10.10.0.0/16"
export NVSHMEM_IB_ENABLE_IBGDA=1
export NVSHMEM_HCA_LIST="bf_roce_${PHY_IDX}:1"
export NVSHMEM_IB_GID_INDEX=3
export NVSHMEM_IB_ADDR_FAMILY=AF_INET
export NVSHMEM_IB_ADDR_RANGE="10.10.0.0/16"
export NVSHMEM_IBGDA_RC_MAP_BY=sm

if command -v set-cuda >/dev/null 2>&1; then
    set-cuda 13.0
fi

IB_IDX=(2 3 0 1 8 9 6 7)

if [[ $1 == "--python" ]];then
    shift
    . $1/bin/activate
    shift
fi

export TORCHINDUCTOR_CACHE_DIR=/tmp/torchinductor_$USER_$RANDOM

"$@"