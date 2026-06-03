#!/bin/bash
PROJECT_ROOT="$(cd "$(dirname "$0")/../.." && pwd)"

echo "after retrained with transferleaning"

python "${PROJECT_ROOT}/scripts/python/inference_video.py" \
    --video "${PROJECT_ROOT}/Videos/Testing_videos/t_video1.mp4" \
    --model "${PROJECT_ROOT}/runs/detect/runs/taburat_finetune_v13/weights/best.pt" \
    --conf 0.5 --slowdown 2

"""
python "${PROJECT_ROOT}/scripts/python/inference_video.py" \
    --video "${PROJECT_ROOT}/Videos/Testing_videos/t_video2.mp4" \
    --model "${PROJECT_ROOT}/runs/detect/runs/taburat_finetune_v13/weights/best.pt" \
    --conf 0.5 --slowdown 1
"""
echo "before transferlearning applied, only trained on synthetic data"

python "${PROJECT_ROOT}/scripts/python/inference_video.py" \
    --video "${PROJECT_ROOT}/Videos/Testing_videos/t_video1.mp4" \
    --model "${PROJECT_ROOT}/runs/detect/runs/taburat_v1/weights/best.pt" \
    --conf 0.2 --slowdown 2