#!/bin/bash

# Activate conda environment in my case its a conda environment
source /opt/miniconda/etc/profile.d/conda.sh
conda activate torch_env

# Check all dependacies  are installed otherwise promt user to install using pip:

# is sam2 installed

# is pip packages installed


# 
# params: --video "path" --output "path", --checkpoint "path", --config "path", --sample
: '
Start frame labeller:

Description:
    -- Uses sam2 segmentation on individual frames on a video to create 2d boundary boxes that can be u

Params:
    --video:        "rpath" 
    --output:       "path"  Storage of labelled data and corresponding .txt files
    --checkpoint:   "path"  Segmentation model example: sam2.1_hiera_large.pt
    --config:       "path"  Yaml file related to network, relative path from sam2
    --sample_every: "int"   sample rate from video
    --class_id:     "int"   Object id for labelling
    --display_w:    "int"   Resolution
    --display_h:    "int"   Resolution
'

PROJECT_ROOT="$(cd "$(dirname "$0")/../.." && pwd)"

SAM2_CHECKPOINT="/opt/sam2/checkpoints/sam2.1_hiera_large.pt"
SAM2_CONFIG="configs/sam2.1/sam2.1_hiera_l.yaml"
OUTDIR_FRAMES="${PROJECT_ROOT}/Videos/labelled_frames"
SAMPLE_EVERY=3
CLASS_ID=0
DISPLAY_W=1280
DISPLAY_H=720
# ─────────────────────────────────────────────────────────────────

# Videos used for creating labelled data:
video1="video1.mp4"
video2="video2.mp4"
video3="video3.mp4"
video4="video4.mp4"


for video in "$video1" "$video2" "$video3" "$video4"; do
    name="${video%.mp4}"  # strips .mp4 → video1, video2 etc.
    python "${PROJECT_ROOT}/scripts/python/sam2_label_video.py" \
        --video        "${PROJECT_ROOT}/Videos/${video}" \
         --frames_dir   "${PROJECT_ROOT}/video_frames" \
        --output       "${OUTDIR_FRAMES}/${name}" \
        --checkpoint   "$SAM2_CHECKPOINT" \
        --config       "$SAM2_CONFIG" \
        --sample_every $SAMPLE_EVERY \
        --class_id     $CLASS_ID \
        --display_w    $DISPLAY_W \
        --display_h    $DISPLAY_H
done

