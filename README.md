# YoloChair — Sim-to-Real Object Detection

> Train a YOLO model to detect a real object using only synthetic data from Isaac Sim, then improve it with transfer learning on real video labeled through SAM2.

## Overview

This project explores the sim-to-real pipeline for object detection. A taburet (stool) is modeled in CAD, converted to USD, and placed inside NVIDIA Isaac Sim where a custom Python script generates thousands of labeled training images with randomized environments, lighting, textures and camera angles. A YOLO model is trained entirely on this synthetic data, then finetuned on real video footage where labels are generated semi-automatically using Meta's SAM2 segmentation model.



The result is a detection model that works on real video, bootstrapped almost entirely from simulation — with only a small amount of real labeled data added through transfer learning to close the domain gap.


The result of this can be seen in the youtube video below:  
<a href="https://youtu.be/XNB_r5-67Wo">
  <img src="docs/media/interference_post_transfer.png" width="500" />
</a>

All synthetic data was generated through Isaac Sim using a pythong script. Pictures of the cad model and a fram from the simulation can be seen below.  
<p>
  <img src="docs/media/usd_taburat.png" width="20%" />
  <img src="docs/media/example_of_isaac_running.png" width="48%" />
</p>

## Key Skills Demonstrated

`Python` · `Isaac Sim` · `YOLO / Ultralytics` · `SAM2` · `Transfer Learning` · `Synthetic Data Generation` · `Domain Randomization` · `OpenCV` · `PyTorch`

## Pipeline

```
  CAD Model                Synthetic Data             YOLO Training
┌───────────┐         ┌──────────────────┐        ┌─────────────────┐
│ taburat   │──USD──▶ │  Isaac Sim SDG   │──img──▶│  Train on       │
│ (.obj)    │         │  (domain random) │  +lbl  │  synthetic data │
└───────────┘         └──────────────────┘        └────────┬────────┘
                                                           │
                                                       best.pt
                                                           │
  Real Videos              SAM2 Labeling              Finetuning
┌───────────┐         ┌──────────────────┐        ┌────────▼────────┐
│ phone     │──vid──▶ │  Interactive     │──img──▶│  Transfer learn │
│ recordings│         │  segmentation    │  +lbl  │  on real + syn  │
└───────────┘         └──────────────────┘        └─────────────────┘
```

### 1. Synthetic Data Generation — `scripts/python/create_synthetic_data.py`

The script communicates with a running Isaac Sim instance through the VSCode extension — Isaac Sim runs the simulation while the script controls scene randomization and capture via the Replicator API.

<img src="docs/media/vscode_integration1.png" width="20%" />

Each frame randomizes camera position, object pose, floor and wall textures, lighting color and intensity, and distractor objects scattered around the scene. The script uses a class-based architecture with mixin patterns for prim manipulation (`MovePrimsMixin`), semantic labeling (`SetSemanticsMixin`), and the main generator (`SDGGenerator`).

Examples of generated training images with bounding box annotations:
<p>
  <img src="docs/media/bounding_box_2d_tight_fast_0000.png" width="48%" />
  <img src="docs/media/bounding_box_2d_tight_fast_0001.png" width="48%" />
</p>
<p>
  <img src="docs/media/bounding_box_2d_tight_fast_0004.png" width="48%" />
  <img src="docs/media/bounding_box_2d_tight_fast_0005.png" width="48%" />
</p>

### 2. YOLO Training — `notebooks/yolo_training.ipynb`

Trains a YOLOv8 model from scratch on the synthetic dataset. The notebook converts Isaac Sim's Replicator output format into YOLO-compatible labels, splits into train/val sets, and runs training through the Ultralytics API.

### 3. SAM2 Video Labeling — `scripts/python/sam2_label_video.py`

An interactive tool for labeling real video footage. You click on the object in the first frame, SAM2 propagates the segmentation mask through all frames, and the script converts the masks to YOLO bounding box format. This generates labeled real data with minimal manual effort — you click once per video instead of drawing boxes on hundreds of frames.

<img src="docs/media/sam2_labeling.png" width="60%" />

The labeling pipeline is orchestrated through `scripts/bash/label_videos.sh`, which loops over all recorded videos and calls the labeler for each one.

### 4. Finetuning — `scripts/python/finetune.py`

Combines synthetic and real labeled data, splits each 80/20 independently, merges the splits, and finetunes from the synthetic-only checkpoint. Uses a low learning rate, frozen backbone layers, and moderate augmentation to avoid catastrophic forgetting of the synthetic pretraining.

### 5. Inference — `scripts/python/inference_video.py`

Runs the finetuned model on video with live bounding box visualization. Supports confidence thresholds, playback speed control, and optional output recording.

When lookiung at the interference we can see that there are certain angles that is harder to detect and certain backgrounds that can be problematic. This is due to missing gaps in our dataset which we would need more data to fill out.

## Project Structure

```
.
├── scripts/
│   ├── python/
│   │   ├── create_synthetic_data.py  # Isaac Sim synthetic data generator
│   │   ├── sam2_label_video.py       # Interactive SAM2 video labeler
│   │   ├── finetune.py               # Transfer learning trainer
│   │   └── inference_video.py        # Live video inference viewer
│   └── bash/
│       ├── label_videos.sh           # Run SAM2 labeling on all videos
│       └── quick_inference.sh        # Run inference on test videos
│
├── custom_usd/                       # CAD source (.obj) and USD model
├── Generated_Data/                   # Synthetic training images + labels
├── Videos/
│   ├── *.mp4                         # Real video recordings
│   ├── Testing_videos/               # Held-out test videos
│   └── labelled_frames/              # SAM2-generated labels per video
│
├── notebooks/
│   ├── yolo_training.ipynb           # YOLO training and dataset generation
│   └── sam2_labeling.ipynb           # SAM2 exploration (development notebook)
│
├── weights/                          # Trained model checkpoints
├── runs/                             # Training outputs (gitignored)
├── visualization/                    # Replicator visualization samples
├── docs/
│   └── media/                        # Screenshots for README
│
├── dataset.yaml                      # Dataset config for initial training
├── dataset_finetune.yaml             # Dataset config for finetuning
├── train.txt / val.txt               # Image lists (generated)
└── train_finetune.txt / val_finetune.txt
```

## What I Learned

- Domain randomization is critical for sim-to-real transfer — randomizing textures, lighting and distractors matters more than photorealism
- SAM2 video propagation massively reduces labeling effort for real data, turning hours of manual annotation into a few clicks per video
- Transfer learning with a low learning rate and frozen backbone layers preserves synthetic pretraining while adapting to the real domain
- The Isaac Sim Replicator API requires careful management of semantics, prim transforms and render products — the mixin class architecture kept this manageable

## License

MIT