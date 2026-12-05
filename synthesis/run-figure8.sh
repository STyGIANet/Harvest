#!/bin/bash
# Reproduce Figure 8 (multi-port all-to-all, 3-D surface).
# Usage: ./run-figure8.sh <max-parallel-jobs>   (run inside the Harvest Docker container)
# The figure shows 8 nodes for ports 1-4 and 16 nodes for 8 ports.

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
COLL_DIR=$SCRIPT_DIR/collectives
TOPO_DIR=$SCRIPT_DIR/topologies
DUMP_DIR=$SCRIPT_DIR/dump
if [[ ! -d $TOPO_DIR ]];then
	mkdir -p $TOPO_DIR
fi
if [[ ! -d $DUMP_DIR ]];then
	mkdir -p $DUMP_DIR
fi

if [[ ! $1 =~ ^[1-9][0-9]*$ ]];then
	echo "Usage: $0 <max-parallel-jobs>" >&2
	exit 1
fi
NUM_PARALLEL=$1
N_CORES=$(nproc)
mkdir -p $COLL_DIR

# Fig 8 configs
BANDWIDTHS=(800)
ALPHAS=(500)
DELTAS=(500)
# Reconfiguration delays swept
ALPHARS=(10 100 1000 10000 100000 1000000 100000000)

MESSAGE_SIZES=(1024 4096 16384 65536 262144 1048576 \
 4194304 16777216 67108864 268435456)
MESSAGE_NAMES=(1KB 4KB 16KB 64KB 256KB 1MB 4MB 16MB \
64MB 256MB)

LOGGING=0
RELAXATION=0
RD=0

cd $SCRIPT_DIR
./buildCpp.sh
NUM_EXPS=0

########## Generate collectives ##########

NODES=(8 16)
PORTS=(1 2 3 4 8)
ALGS=(all-to-all-nd)

echo "Generating All to All"

for N in ${NODES[@]};do
	for P in ${PORTS[@]};do
		for ALG in ${ALGS[@]};do
			for IDX in ${!MESSAGE_SIZES[@]};do
				MESSAGE_SIZE=${MESSAGE_SIZES[$IDX]}
				MESSAGE_NAME=${MESSAGE_NAMES[$IDX]}
				OUTFILE=$COLL_DIR/collective-$ALG-$N-$P-$MESSAGE_NAME.json
				python3 generate-collective.py $N $MESSAGE_SIZE $P $ALG $OUTFILE &
				while [[ $(ps aux | grep 'python3 generate-collective' | wc -l) -ge $N_CORES ]]; do
					echo "Waiting for cpu cores...!"
					sleep 2
				done
			done
		done
	done
done
wait  # collectives must be complete before synthesis

########## Synthesize schedules ##########

echo "Generating All to All"
PORTS=(1 2 3 4 8)
NODES=(16 8)
ALGS=(all-to-all-nd)

for N in ${NODES[@]};do
	for BANDWIDTH in ${BANDWIDTHS[@]};do
		for ALPHA_DELTA_ID in ${!ALPHAS[@]};do
			ALPHA=${ALPHAS[$ALPHA_DELTA_ID]}
			DELTA=${DELTAS[$ALPHA_DELTA_ID]}
			for P in ${PORTS[@]};do
				for ALPHA_R in ${ALPHARS[@]};do
					if [[ $N == $P ]];then
						echo "N=P continuing... $N $P"
						continue
					fi
					for ALG in ${ALGS[@]};do
						if [[ $ALG == "all-reduce-rd-nd" ]];then
							RD=0
						else
							RD=0
						fi
						for IDX in ${!MESSAGE_SIZES[@]};do
							MESSAGE_SIZE=${MESSAGE_SIZES[$IDX]}
							MESSAGE_NAME=${MESSAGE_NAMES[$IDX]}
							COLLECTIVE_FILE=$COLL_DIR/collective-$ALG-$N-$P-$MESSAGE_NAME.json
							OUTFILE=$TOPO_DIR/harvest-$ALG-$N-$P-$MESSAGE_NAME-$BANDWIDTH-$ALPHA-$DELTA-$ALPHA_R-$RELAXATION.json
							DUMPFILE=$DUMP_DIR/harvest-$ALG-$N-$P-$MESSAGE_NAME-$BANDWIDTH-$ALPHA-$DELTA-$ALPHA_R-$RELAXATION.dump
							NUM_EXPS=$(( $NUM_EXPS + 1 ))
							while [[ $(ps aux | grep 'run-figure8.sh' | wc -l) -gt $NUM_PARALLEL ]];do
								sleep 2
								echo "waiting at $NUM_EXPS..."
							done
							echo "synthesize-schedule $COLLECTIVE_FILE $P $BANDWIDTH $ALPHA $DELTA $ALPHA_R $LOGGING $RELAXATION $RD $OUTFILE"
							time (./synthesize-schedule $COLLECTIVE_FILE $P $BANDWIDTH $ALPHA $DELTA $ALPHA_R $LOGGING $RELAXATION $RD $OUTFILE > $DUMPFILE 2> $DUMPFILE; echo "################################"; echo $OUTFILE; echo "############################") &
						done
					done
				done
			done
		done
	done
done
wait  # all schedules must be complete before plotting

########## Parse and plot ##########
python3 fig8.py
echo "Figure 8 written to $SCRIPT_DIR/plots/"
