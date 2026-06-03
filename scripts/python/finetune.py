"""
Fine-tuning Dataset Generator + Transfer Learning Trainer
===========================================================
Combines synthetic SDG data and real SAM2-labelled data into
a single dataset, splits both 80/20 independently, merges the
splits, and fine-tunes from the existing best.pt checkpoint.

Run from root folder:
    python finetune.py

Or with arguments:
    python finetune.py \\
        --synthetic_dir  ./Generated_Data \\
        --real_dir       ./Videos/labelled_frames \\
        --model          ./runs/taburat_v1/weights/best.pt \\
        --epochs         30 \\
        --lr             0.0001 \\
        --freeze         10
"""

import os
import yaml
import random
import argparse
from pathlib import Path
from ultralytics import YOLO


# ── Argument parser ───────────────────────────────────────────────────────────

def build_parser():
    p = argparse.ArgumentParser(
        description="Generate fine-tuning dataset and train from synthetic best.pt"
    )
    p.add_argument("--synthetic_dir",
                   default="./Generated_Data",
                   help="Root folder containing synthetic render folders (default: ./Generated_Data)")
    p.add_argument("--real_dir",
                   default="./Videos/labelled_frames",
                   help="Root folder containing real labelled video subfolders (default: ./Videos/labelled_frames)")
    p.add_argument("--output_yaml",
                   default="./dataset_finetune.yaml",
                   help="Output dataset yaml path (default: ./dataset_finetune.yaml)")
    p.add_argument("--train_txt",
                   default="./train_finetune.txt",
                   help="Output train image list (default: ./train_finetune.txt)")
    p.add_argument("--val_txt",
                   default="./val_finetune.txt",
                   help="Output val image list (default: ./val_finetune.txt)")
    p.add_argument("--model",
                   default="./runs/taburat_v1/weights/best.pt",
                   help="Path to pretrained weights to fine-tune from (default: best.pt)")
    p.add_argument("--epochs",
                   type=int,
                   default=30,
                   help="Number of fine-tuning epochs (default: 30)")
    p.add_argument("--lr",
                   type=float,
                   default=0.0001,
                   help="Learning rate — keep low to avoid catastrophic forgetting (default: 0.0001)")
    p.add_argument("--freeze",
                   type=int,
                   default=10,
                   help="Number of layers to freeze from backbone (default: 10)")
    p.add_argument("--batch",
                   type=int,
                   default=8,
                   help="Batch size (default: 8)")
    p.add_argument("--imgsz",
                   type=int,
                   default=1280,
                   help="Image size (default: 1280)")
    p.add_argument("--project",
                   default="./runs",
                   help="Output folder for training runs (default: ./runs)")
    p.add_argument("--name",
                   default="taburat_finetune_v1",
                   help="Run name (default: taburat_finetune_v1)")
    p.add_argument("--split",
                   type=float,
                   default=0.8,
                   help="Train split ratio (default: 0.8)")
    p.add_argument("--seed",
                   type=int,
                   default=42,
                   help="Random seed (default: 42)")
    p.add_argument("--class_names",
                   nargs="+",
                   default=["taburat"],
                   help="Class names (default: taburat)")
    p.add_argument("--yaml_only",
                   action="store_true",
                   help="Only generate dataset yaml, skip training")
    return p


# ── Image collection ──────────────────────────────────────────────────────────

def collect_synthetic_images(synthetic_dir):
    """Collect all .png images from rgb subfolders in Generated_Data."""
    images = []
    render_folders = sorted([
        d for d in os.listdir(synthetic_dir)
        if os.path.isdir(os.path.join(synthetic_dir, d))
    ])
    for folder in render_folders:
        rgb_dir = os.path.join(synthetic_dir, folder, "rgb")
        if not os.path.isdir(rgb_dir):
            continue
        imgs = sorted([
            os.path.join(rgb_dir, f)
            for f in os.listdir(rgb_dir)
            if f.endswith(".png")
        ])
        images.extend(imgs)
        print(f"  [synthetic] {folder}/rgb → {len(imgs)} images")
    return images


def collect_real_images(real_dir):
    """Collect all .jpg images from video subfolders in labelled_frames."""
    images = []
    video_folders = sorted([
        d for d in os.listdir(real_dir)
        if os.path.isdir(os.path.join(real_dir, d))
    ])
    for folder in video_folders:
        folder_path = os.path.join(real_dir, folder)
        imgs = sorted([
            os.path.join(folder_path, f)
            for f in os.listdir(folder_path)
            if f.endswith(".jpg")
        ])
        images.extend(imgs)
        print(f"  [real]      {folder} → {len(imgs)} images")
    return images


# ── Split and merge ───────────────────────────────────────────────────────────

def split_images(images, train_ratio, seed):
    random.seed(seed)
    shuffled = images.copy()
    random.shuffle(shuffled)
    split_idx = max(1, int(len(shuffled) * train_ratio))
    return shuffled[:split_idx], shuffled[split_idx:]


def write_txt(path, images):
    with open(path, "w") as f:
        f.write("\n".join(images))


# ── Dataset yaml ──────────────────────────────────────────────────────────────

def generate_yaml(output_yaml, train_txt, val_txt, class_names):
    dataset = {
        "path"  : ".",
        "train" : train_txt,
        "val"   : val_txt,
        "nc"    : len(class_names),
        "names" : class_names,
    }
    with open(output_yaml, "w") as f:
        yaml.dump(dataset, f, default_flow_style=False, sort_keys=False)

    print(f"\nSaved → {output_yaml}")
    print("Contents:")
    with open(output_yaml, "r") as f:
        print(f.read())


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    args = build_parser().parse_args()

    print("── Collecting images ─────────────────────────────────────────────")
    synthetic_images = collect_synthetic_images(args.synthetic_dir)
    real_images      = collect_real_images(args.real_dir)

    print(f"\nSynthetic total : {len(synthetic_images)}")
    print(f"Real total      : {len(real_images)}")
    print(f"Combined total  : {len(synthetic_images) + len(real_images)}")

    print("\n── Splitting 80/20 independently ────────────────────────────────")
    syn_train,  syn_val  = split_images(synthetic_images, args.split, args.seed)
    real_train, real_val = split_images(real_images,      args.split, args.seed)

    train_images = syn_train  + real_train
    val_images   = syn_val    + real_val

    # Shuffle merged lists so batches contain mixed synthetic+real
    random.seed(args.seed)
    random.shuffle(train_images)
    random.shuffle(val_images)

    print(f"Train : {len(train_images)}  ({len(syn_train)} synthetic + {len(real_train)} real)")
    print(f"Val   : {len(val_images)}  ({len(syn_val)} synthetic + {len(real_val)} real)")

    print("\n── Writing split files ───────────────────────────────────────────")
    write_txt(args.train_txt, train_images)
    write_txt(args.val_txt,   val_images)
    print(f"Saved → {args.train_txt}")
    print(f"Saved → {args.val_txt}")

    generate_yaml(args.output_yaml, args.train_txt, args.val_txt, args.class_names)

    if args.yaml_only:
        print("--yaml_only flag set, skipping training.")
        return

    print("── Fine-tuning ───────────────────────────────────────────────────")
    print(f"Starting from   : {args.model}")
    print(f"Epochs          : {args.epochs}")
    print(f"Learning rate   : {args.lr}")
    print(f"Frozen layers   : {args.freeze}")
    print(f"Batch size      : {args.batch}")
    print(f"Image size      : {args.imgsz}")

    model = YOLO(args.model)

    results = model.train(
        data      = args.output_yaml,
        epochs    = args.epochs,
        imgsz     = args.imgsz,
        batch     = args.batch,
        device    = 0,
        project   = args.project,
        name      = args.name,

        # Low lr to avoid catastrophic forgetting
        optimizer = "AdamW",
        lr0       = args.lr,
        lrf       = 0.01,

        # Freeze early backbone layers
        freeze    = args.freeze,

        # Moderate augmentation
        hsv_h     = 0.015,
        hsv_s     = 0.5,
        hsv_v     = 0.3,
        flipud    = 0.0,
        fliplr    = 0.5,
        mosaic    = 1.0,

        plots     = True,
        save      = True,
        verbose   = True,
    )

    print(f"\nFine-tuning complete!")
    print(f"Best model → {results.save_dir}/weights/best.pt")


if __name__ == "__main__":
    main()