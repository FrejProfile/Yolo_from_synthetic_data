"""
SAM2 Video Labeller → YOLO Format
====================================
Extracts frames from a video, lets you interactively click on an object,
propagates the segmentation through all frames using SAM2VideoPredictor,
and saves YOLO .txt label files next to each frame.

Usage:
    python sam2_label_video.py --video ./real_video.mp4 --output ./real_labels

Full example:
    python sam2_label_video.py \\
        --video        ./real_video.mp4 \\
        --output       ./real_labels \\
        --checkpoint   /opt/sam2/checkpoints/sam2.1_hiera_large.pt \\
        --config       configs/sam2.1/sam2.1_hiera_l.yaml \\
        --sample_every 5 \\
        --class_id     0 \\
        --display_w    720 \\
        --display_h    1280

Controls (interactive window):
    Left click      add positive point (object)
    Right click     add negative point (background)
    Middle click    undo last point
    ENTER           confirm and propagate
    Q               quit
"""

import os
import cv2
import torch
import shutil
import argparse
import numpy as np
from pathlib import Path


# ── Argument parser ───────────────────────────────────────────────────────────

def build_parser():
    p = argparse.ArgumentParser(
        description="SAM2 video labeller — interactive segmentation to YOLO format"
    )
    p.add_argument("--video",
                   required=True,
                   help="Path to input video file")
    p.add_argument("--output",
                   default="./real_labels",
                   help="Output directory for frames + YOLO .txt files (default: ./real_labels)")
    p.add_argument("--frames_dir",
                   default="./video_frames",
                   help="Temporary directory for extracted frames (default: ./video_frames)")
    p.add_argument("--checkpoint",
                   default="/opt/sam2/checkpoints/sam2.1_hiera_large.pt",
                   help="Path to SAM2 checkpoint .pt file")
    p.add_argument("--config",
                   default="configs/sam2.1/sam2.1_hiera_l.yaml",
                   help="SAM2 config file (default: sam2.1_hiera_l.yaml)")
    p.add_argument("--sample_every",
                   type=int,
                   default=5,
                   help="Extract every Nth frame from video (default: 5)")
    p.add_argument("--class_id",
                   type=int,
                   default=0,
                   help="YOLO class ID to assign to all detections (default: 0)")
    p.add_argument("--display_w",
                   type=int,
                   default=720,
                   help="Display window width (default: 720)")
    p.add_argument("--display_h",
                   type=int,
                   default=1280,
                   help="Display window height (default: 1280)")
    p.add_argument("--keep_frames",
                   action="store_true",
                   help="Keep extracted frames dir after completion (default: delete it)")
    return p


# ── Frame extraction ──────────────────────────────────────────────────────────

def extract_frames(video_path, frames_dir, sample_every):
    
    # Clean up any existing frames first
    if os.path.exists(frames_dir):
        shutil.rmtree(frames_dir)
    Path(frames_dir).mkdir(parents=True, exist_ok=True)

    cap   = cv2.VideoCapture(video_path)
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps   = cap.get(cv2.CAP_PROP_FPS)

    print(f"Video   : {total} frames @ {fps:.1f}fps")
    print(f"Sampling: every {sample_every}th frame")

    saved = 0
    idx   = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        if idx % sample_every == 0:
            # Rotate portrait to landscape for consistency with synthetic data
            if frame.shape[0] > frame.shape[1]:
                frame = cv2.rotate(frame, cv2.ROTATE_90_CLOCKWISE)
                print(f"  [rotate] portrait → landscape")
            cv2.imwrite(os.path.join(frames_dir, f"{saved:05d}.jpg"), frame)
            saved += 1
        idx += 1

    cap.release()
    print(f"Extracted {saved} frames → {frames_dir}\n")
    return saved


# ── SAM2 setup ────────────────────────────────────────────────────────────────

def load_sam2(config, checkpoint):
    from sam2.build_sam import build_sam2_video_predictor
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Device  : {device}")
    predictor = build_sam2_video_predictor(config, checkpoint, device=device)
    print("SAM2 loaded!\n")
    return predictor, device


# ── Interactive clicking ──────────────────────────────────────────────────────

WIN = "SAM2_labeler"

class Clicker:
    def __init__(self, frame, orig_w, orig_h, display_w, display_h,
                 predictor, inference_state, object_id):
        self.frame           = frame
        self.orig_w          = orig_w
        self.orig_h          = orig_h
        self.display_w       = display_w
        self.display_h       = display_h
        self.predictor       = predictor
        self.inference_state = inference_state
        self.object_id       = object_id
        self.click_points    = []
        self.click_labels    = []
        self.current_mask    = None

    def mouse_callback(self, event, x, y, flags, param):
        rx = int(x * self.orig_w / self.display_w)
        ry = int(y * self.orig_h / self.display_h)

        if event == cv2.EVENT_LBUTTONDOWN:
            self.click_points.append([rx, ry])
            self.click_labels.append(1)
            print(f"  [+] Positive ({rx}, {ry})")
            self._update_mask()

        elif event == cv2.EVENT_RBUTTONDOWN:
            self.click_points.append([rx, ry])
            self.click_labels.append(0)
            print(f"  [-] Negative ({rx}, {ry})")
            self._update_mask()

        elif event == cv2.EVENT_MBUTTONDOWN:
            if self.click_points:
                self.click_points.pop()
                self.click_labels.pop()
                print("  [undo] Removed last point")
                self._update_mask()

    def _update_mask(self):
        if not self.click_points:
            self.current_mask = None
            self.redraw()
            return

        with torch.inference_mode():
            self.predictor.reset_state(self.inference_state)
            _, _, mask_logits = self.predictor.add_new_points_or_box(
                inference_state = self.inference_state,
                frame_idx       = 0,
                obj_id          = self.object_id,
                points          = np.array(self.click_points, dtype=np.float32),
                labels          = np.array(self.click_labels, dtype=np.int32),
            )
        self.current_mask = (mask_logits[0] > 0.0).cpu().numpy().squeeze().astype(bool)
        self.redraw()

    def redraw(self):
        vis = self.frame.copy()

        if self.current_mask is not None:
            vis[self.current_mask] = (
                vis[self.current_mask] * 0.5 + np.array([0, 200, 0]) * 0.5
            ).astype(np.uint8)

        for pt, lbl in zip(self.click_points, self.click_labels):
            color = (0, 255, 0) if lbl == 1 else (0, 0, 255)
            cv2.circle(vis, (pt[0], pt[1]), 8, color, -1)
            cv2.circle(vis, (pt[0], pt[1]), 10, (255, 255, 255), 2)

        cv2.putText(vis, "L=positive  R=negative  M=undo  ENTER=confirm  Q=quit",
                    (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

        display = cv2.resize(vis, (self.display_w, self.display_h))
        cv2.imshow(WIN, display)


def interactive_click(frame, predictor, inference_state, object_id,
                      display_w, display_h):
    """Show frame, let user click, return confirmed click points and labels."""
    orig_h, orig_w = frame.shape[:2]

    clicker = Clicker(frame, orig_w, orig_h, display_w, display_h,
                      predictor, inference_state, object_id)

    cv2.namedWindow(WIN, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(WIN, display_w, display_h)
    clicker.redraw()
    cv2.waitKey(1)
    cv2.setMouseCallback(WIN, clicker.mouse_callback)

    print("  Click the object → ENTER to confirm | Q to quit")

    while True:
        key = cv2.waitKey(20) & 0xFF
        if key == 13:   # ENTER
            if clicker.click_points:
                print(f"  Confirmed with {len(clicker.click_points)} point(s)")
                return clicker.click_points, clicker.click_labels
            else:
                print("  No points added — click the object first!")
        elif key == ord('q'):
            return None, None


# ── Mask → YOLO bbox ──────────────────────────────────────────────────────────

def mask_to_yolo(mask, img_w, img_h):
    ys, xs = np.where(mask)
    if len(xs) == 0:
        return None
    x1, x2 = xs.min(), xs.max()
    y1, y2 = ys.min(), ys.max()
    xc = ((x1 + x2) / 2) / img_w
    yc = ((y1 + y2) / 2) / img_h
    w  = (x2 - x1) / img_w
    h  = (y2 - y1) / img_h
    return (
        max(0.0, min(1.0, xc)),
        max(0.0, min(1.0, yc)),
        max(0.0, min(1.0, w)),
        max(0.0, min(1.0, h)),
    )


# ── Preview propagated masks ──────────────────────────────────────────────────

def preview_masks(frames_dir, frame_masks, display_w, display_h):
    print("\nPreviewing masks — A/D to navigate | Q to quit")
    frame_files = sorted(os.listdir(frames_dir))
    idx = 0

    while True:
        fname     = frame_files[idx]
        frame_img = cv2.imread(os.path.join(frames_dir, fname))
        mask      = frame_masks.get(idx)
        ih, iw    = frame_img.shape[:2]

        vis = frame_img.copy()
        if mask is not None and mask.sum() > 0:
            bbox = mask_to_yolo(mask, iw, ih)
            if bbox is not None:
                xc, yc, w, h = bbox
                x1 = int((xc - w / 2) * iw)
                y1 = int((yc - h / 2) * ih)
                x2 = int((xc + w / 2) * iw)
                y2 = int((yc + h / 2) * ih)
                cv2.rectangle(vis, (x1, y1), (x2, y2), (0, 200, 0), 2)
                cv2.putText(vis, f"class 0  {w*iw:.0f}x{h*ih:.0f}px",
                            (x1, y1 - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 200, 0), 2)

        cv2.putText(vis, f"Frame {idx+1}/{len(frame_files)}",
                    (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        cv2.putText(vis, "A=prev  D=next  Q=save and exit",
                    (10, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

        cv2.imshow(WIN, cv2.resize(vis, (display_w, display_h)))

        key = cv2.waitKey(0) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('a'):
            idx = max(0, idx - 1)
        elif key == ord('d'):
            idx = min(len(frame_files) - 1, idx + 1)

    cv2.destroyAllWindows()


# ── Save labels ───────────────────────────────────────────────────────────────

def save_labels(frames_dir, frame_masks, output_dir, class_id):
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    frame_files = sorted(os.listdir(frames_dir))
    written = 0
    empty   = 0

    for frame_idx, fname in enumerate(frame_files):
        src     = os.path.join(frames_dir, fname)
        dst_img = os.path.join(output_dir, fname)
        dst_txt = os.path.join(output_dir, fname.replace(".jpg", ".txt"))

        shutil.copy(src, dst_img)

        mask = frame_masks.get(frame_idx)
        if mask is None or mask.sum() == 0:
            open(dst_txt, "w").close()
            empty += 1
            continue

        img    = cv2.imread(src)
        ih, iw = img.shape[:2]
        bbox   = mask_to_yolo(mask, iw, ih)

        if bbox is None:
            open(dst_txt, "w").close()
            empty += 1
        else:
            xc, yc, w, h = bbox
            with open(dst_txt, "w") as f:
                f.write(f"{class_id} {xc:.6f} {yc:.6f} {w:.6f} {h:.6f}\n")
            written += 1

    print(f"Labels written : {written}")
    print(f"Empty frames   : {empty}")
    print(f"Output         : {output_dir}")


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    args = build_parser().parse_args()

    # Step 1 — extract frames
    extract_frames(args.video, args.frames_dir, args.sample_every)

    # Step 2 — load SAM2
    predictor, _ = load_sam2(args.config, args.checkpoint)

    with torch.inference_mode():
        inference_state = predictor.init_state(video_path=args.frames_dir)

    print(f"Loaded {inference_state['num_frames']} frames into SAM2\n")

    # Step 3 — interactive click on frame 0
    frame = cv2.imread(os.path.join(args.frames_dir, "00000.jpg"))
    print(f"Frame shape: {frame.shape}")
    print("\nClick on the object in frame 0 then press ENTER to propagate:")

    points, labels = interactive_click(
        frame, predictor, inference_state,
        object_id = 1,
        display_w = args.display_w,
        display_h = args.display_h,
    )

    if points is None:
        print("Quit by user.")
        return

    # Re-add confirmed points to clean inference state
    with torch.inference_mode():
        predictor.reset_state(inference_state)
        predictor.add_new_points_or_box(
            inference_state = inference_state,
            frame_idx       = 0,
            obj_id          = 1,
            points          = np.array(points, dtype=np.float32),
            labels          = np.array(labels, dtype=np.int32),
        )

    # Step 4 — propagate through all frames
    print("\nPropagating through all frames...")
    frame_masks = {}

    with torch.inference_mode():
        for frame_idx, obj_ids, mask_logits in predictor.propagate_in_video(inference_state):
            mask = (mask_logits[0] > 0.0).cpu().numpy().squeeze().astype(bool)
            frame_masks[frame_idx] = mask
            print(f"  Frame {frame_idx+1:03d} | masked px: {mask.sum()}", end="\r")

    print(f"\nPropagated {len(frame_masks)} frames!")

    # Step 5 — preview
    preview_masks(args.frames_dir, frame_masks, args.display_w, args.display_h)

    # Step 6 — save YOLO labels
    save_labels(args.frames_dir, frame_masks, args.output, args.class_id)

    # Step 7 — cleanup temp frames unless --keep_frames
    if not args.keep_frames:
        shutil.rmtree(args.frames_dir)
        print(f"Cleaned up temp frames: {args.frames_dir}")

    print("\nDone!")


if __name__ == "__main__":
    main()