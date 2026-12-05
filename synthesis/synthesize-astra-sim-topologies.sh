#!/bin/bash
# Synthesize the reconfigurable topologies used by astra-sim (astra-sim/acad/reconfigurable-topologies).
# Usage: ./synthesize-astra-sim-topologies.sh <max-parallel-jobs>   (run inside the Harvest Docker container)
# Files are named as astra-sim expects and are written to synthesis/astra-sim-topologies/.

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
COLL_DIR=$SCRIPT_DIR/collectives
DUMP_DIR=$SCRIPT_DIR/dump
OUT_DIR=$SCRIPT_DIR/astra-sim-topologies
mkdir -p $COLL_DIR $DUMP_DIR $OUT_DIR

if [[ ! $1 =~ ^[1-9][0-9]*$ ]];then
	echo "Usage: $0 <max-parallel-jobs>" >&2
	exit 1
fi
NUM_PARALLEL=$1
N_CORES=$(nproc)

N=64
BANDWIDTH=800
LOGGING=0
RELAXATION=0
RD=0

# Reconfiguration delays swept (ns)
ALPHARS=(10 100 1000 10000 100000 1000000 10000000 100000000)

MESSAGE_SIZES=(1024 4096 16384 65536 262144 1048576 4194304 16777216 67108864 268435456 1073741824)
MESSAGE_NAMES=(1KB 4KB 16KB 64KB 256KB 1MB 4MB 16MB 64MB 256MB 1GB)
# halvingDoubling is also synthesized for 2GB and 4GB messages
EXTRA_SIZES=(2147483648 4294967295)
EXTRA_NAMES=(2GB 4GB)

# astra-sim algorithm name, synthesis collective, ports, then alpha:delta pairs (ns)
CONFIGS=(
	"halvingDoubling all-reduce-rd-nd 1 500:500 500:50 10000:500 10000:10000 10000:10 10:10000"
	"halvingDoubling all-reduce-rd-nd 2 500:500 10000:10000 10000:10 10:10000"
	"swing all-reduce-swing-nd 2 500:500 10000:10000 10000:10 10:10000"
	"direct1 all-to-all-nd 1 500:500"
)

cd $SCRIPT_DIR
./buildCpp.sh
NUM_EXPS=0

for CONFIG in "${CONFIGS[@]}";do
	read -r ASIM_ALG ALG P PAIRS <<< "$CONFIG"
	SIZES=("${MESSAGE_SIZES[@]}")
	NAMES=("${MESSAGE_NAMES[@]}")
	if [[ $ASIM_ALG == "halvingDoubling" ]];then
		SIZES+=("${EXTRA_SIZES[@]}")
		NAMES+=("${EXTRA_NAMES[@]}")
	fi

	########## Generate collectives ##########
	echo "Generating $ALG collectives ($P ports)"
	for IDX in ${!SIZES[@]};do
		OUTFILE=$COLL_DIR/collective-$ALG-$N-$P-${NAMES[$IDX]}.json
		python3 generate-collective.py $N ${SIZES[$IDX]} $P $ALG $OUTFILE &
		while [[ $(ps aux | grep 'python3 generate-collective' | wc -l) -ge $N_CORES ]]; do
			echo "Waiting for cpu cores...!"
			sleep 2
		done
	done
	wait  # collectives must be complete before synthesis

	########## Synthesize schedules ##########
	for PAIR in $PAIRS;do
		ALPHA=${PAIR%%:*}
		DELTA=${PAIR##*:}
		for ALPHA_R in ${ALPHARS[@]};do
			for IDX in ${!SIZES[@]};do
				MESSAGE_NAME=${NAMES[$IDX]}
				COLLECTIVE_FILE=$COLL_DIR/collective-$ALG-$N-$P-$MESSAGE_NAME.json
				OUTFILE=$OUT_DIR/harvest-$ASIM_ALG-$N-$P-$MESSAGE_NAME-$BANDWIDTH-$ALPHA-$DELTA-$ALPHA_R-$RELAXATION.json
				DUMPFILE=$DUMP_DIR/harvest-$ASIM_ALG-$N-$P-$MESSAGE_NAME-$BANDWIDTH-$ALPHA-$DELTA-$ALPHA_R-$RELAXATION.dump
				NUM_EXPS=$(( $NUM_EXPS + 1 ))
				while [[ $(ps aux | grep 'synthesize-astra-sim-topologies.sh' | wc -l) -gt $NUM_PARALLEL ]];do
					sleep 2
					echo "waiting at $NUM_EXPS..."
				done
				echo "synthesize-schedule $COLLECTIVE_FILE $P $BANDWIDTH $ALPHA $DELTA $ALPHA_R $LOGGING $RELAXATION $RD $OUTFILE"
				time (./synthesize-schedule $COLLECTIVE_FILE $P $BANDWIDTH $ALPHA $DELTA $ALPHA_R $LOGGING $RELAXATION $RD $OUTFILE > $DUMPFILE 2> $DUMPFILE; echo "################################"; echo $OUTFILE; echo "############################") &
			done
		done
	done
	wait  # finish this algorithm before starting the next
done

echo "astra-sim topologies written to $OUT_DIR"
echo "Copy them into astra-sim/acad/reconfigurable-topologies/ to use them."
