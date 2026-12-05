#!/bin/bash
# Reproduce Figure 6(d) (recursive-doubling reduce-scatter on 8 nodes, emulation parameters).
# Usage: ./run-figure6d.sh <max-parallel-jobs>   (run inside the Harvest Docker container)
# Uses the alpha, delta and bandwidth measured on the emulation testbed (see hardware-emulation).

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
COLL_DIR=$SCRIPT_DIR/collectives
TOPO_DIR=$SCRIPT_DIR/topologies
DUMP_DIR=$SCRIPT_DIR/dump
mkdir -p $COLL_DIR $TOPO_DIR $DUMP_DIR

if [[ ! $1 =~ ^[1-9][0-9]*$ ]];then
	echo "Usage: $0 <max-parallel-jobs>" >&2
	exit 1
fi
NUM_PARALLEL=$1
N_CORES=$(nproc)

# Fig 6(d) configs (bandwidth, alpha and delta measured on the testbed)
BANDWIDTH=85
ALPHA=30320
DELTA=1
# Reconfiguration delays swept (10 and 100000000 are the BvN and static references)
ALPHARS=(10 1000 10000 100000 1000000 100000000)

MESSAGE_SIZES=(16384 24576 32768 49152 65536 98304 131072 196608 262144 393216 \
 524288 786432 1048576 1572864 2097152 3145728 4194304 6291456 8388608 12582912 \
 16777216 25165824 33554432 50331648 67108864 100663296 134217728 201326592 \
 268435456 402653184 536870912 805306368 1073741824 2147483648 4294967295)
MESSAGE_NAMES=(16KB 24KB 32KB 48KB 64KB 96KB 128KB 192KB 256KB 384KB \
 512KB 768KB 1MB 1.5MB 2MB 3MB 4MB 6MB 8MB 12MB \
 16MB 24MB 32MB 48MB 64MB 96MB 128MB 192MB \
 256MB 384MB 512MB 768MB 1GB 2GB 4GB)

LOGGING=0
RELAXATION=0
RD=0

N=8
P=1
ALG=reduce-scatter-rd-nd

cd $SCRIPT_DIR
./buildCpp.sh
NUM_EXPS=0

########## Generate collectives ##########

echo "Generating recursive-doubling reduce-scatter"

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
wait  # collectives must be complete before synthesis

########## Synthesize schedules ##########

echo "Synthesizing schedules"

for ALPHA_R in ${ALPHARS[@]};do
	for IDX in ${!MESSAGE_SIZES[@]};do
		MESSAGE_NAME=${MESSAGE_NAMES[$IDX]}
		COLLECTIVE_FILE=$COLL_DIR/collective-$ALG-$N-$P-$MESSAGE_NAME.json
		OUTFILE=$TOPO_DIR/harvest-$ALG-$N-$P-$MESSAGE_NAME-$BANDWIDTH-$ALPHA-$DELTA-$ALPHA_R-$RELAXATION.json
		DUMPFILE=$DUMP_DIR/harvest-$ALG-$N-$P-$MESSAGE_NAME-$BANDWIDTH-$ALPHA-$DELTA-$ALPHA_R-$RELAXATION.dump
		NUM_EXPS=$(( $NUM_EXPS + 1 ))
		while [[ $(ps aux | grep 'run-figure6d.sh' | wc -l) -gt $NUM_PARALLEL ]];do
			sleep 2
			echo "waiting at $NUM_EXPS..."
		done
		echo "synthesize-schedule $COLLECTIVE_FILE $P $BANDWIDTH $ALPHA $DELTA $ALPHA_R $LOGGING $RELAXATION $RD $OUTFILE"
		time (./synthesize-schedule $COLLECTIVE_FILE $P $BANDWIDTH $ALPHA $DELTA $ALPHA_R $LOGGING $RELAXATION $RD $OUTFILE > $DUMPFILE 2> $DUMPFILE; echo "################################"; echo $OUTFILE; echo "############################") &
	done
done
wait  # all schedules must be complete before plotting

########## Parse and plot ##########
python3 fig6d.py
echo "Figure 6(d) written to $SCRIPT_DIR/plots/"
