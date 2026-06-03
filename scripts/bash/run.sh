#!/bin/bash

: '
  Prerequisites: 
    - open isaac-sim. (Update paths as needed for your system)

'

set -euo pipefail


ISAAC_SIM_PATH="/opt/isaac-sim-standalone-5.0.0-linux-x86_64"
SCRIPT_PATH="$PWD/../python/create_synthetic_data.py"
OUTPUT="$PWD/../../Generated_Data"
STOOL_USD="$PWD/../../custom_usd/taburat.usd"

mkdir -p "$OUTPUT"

cd "$ISAAC_SIM_PATH"
echo "Starting synthetic data generation…"
./python.sh "$SCRIPT_PATH" \
  --usd "$STOOL_USD" \
  --data_dir "$OUTPUT" \
  --width 960 --height 544 \
  --num_frames 50

# we can run headless to save performance for rendoring
