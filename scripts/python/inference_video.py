"""
YOLO Video Inference
=====================
Runs a trained YOLO model on a video file and displays results live.

Usage:
    python inference_video.py --video ./test_video.mp4

Full example:
    python inference_video.py \\
        --video     ./test_video.mp4 \\
        --model     ./runs/taburat_finetune_v1/weights/best.pt \\
        --conf      0.5 \\
        --slowdown  3 \\
        --imgsz     1280

Controls:
    Q        quit
    SPACE    pause / resume
"""

import cv2
import argparse
from ultralytics import YOLO


# ── Argument parser ───────────────────────────────────────────────────────────

def build_parser():
    p = argparse.ArgumentParser(
        description="YOLO live video inference"
    )
    p.add_argument("--video",
                   required=True,
                   help="Path to input video file")
    p.add_argument("--model",
                   default="./runs/taburat_finetune_v1/weights/best.pt",
                   help="Path to YOLO model weights (default: taburat_finetune_v1/best.pt)")
    p.add_argument("--conf",
                   type=float,
                   default=0.5,
                   help="Confidence threshold (default: 0.5)")
    p.add_argument("--imgsz",
                   type=int,
                   default=1280,
                   help="Inference image size (default: 1280)")
    p.add_argument("--slowdown",
                   type=int,
                   default=1,
                   help="Playback slowdown multiplier — 1=normal, 2=half speed (default: 1)")
    p.add_argument("--display_w",
                   type=int,
                   default=1280,
                   help="Display window width (default: 1280)")
    p.add_argument("--display_h",
                   type=int,
                   default=720,
                   help="Display window height (default: 720)")
    p.add_argument("--save",
                   action="store_true",
                   help="Save output video with detections drawn")
    p.add_argument("--output",
                   default="./inference_output.mp4",
                   help="Output video path if --save is set (default: ./inference_output.mp4)")
    return p


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    args  = build_parser().parse_args()
    model = YOLO(args.model)

    cap = cv2.VideoCapture(args.video)
    if not cap.isOpened():
        print(f"ERROR: Could not open video '{args.video}'")
        return

    fps    = cap.get(cv2.CAP_PROP_FPS)
    width  = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total  = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    print(f"Video  : {width}x{height} @ {fps:.1f}fps — {total} frames")
    print(f"Model  : {args.model}")
    print(f"Conf   : {args.conf}")
    print("Press Q to quit | SPACE to pause\n")

    # Optional video writer
    writer = None
    if args.save:
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        writer = cv2.VideoWriter(args.output, fourcc, fps, (width, height))
        print(f"Saving output → {args.output}")

    WIN = "YOLO_inference"
    cv2.namedWindow(WIN, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(WIN, args.display_w, args.display_h)

    frame_idx = 0
    delay     = max(1, int((1000 / fps) * args.slowdown))

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        frame_idx += 1

        # Rotate portrait to landscape
        if frame.shape[0] > frame.shape[1]:
            frame = cv2.rotate(frame, cv2.ROTATE_90_CLOCKWISE)

        # Run inference
        results = model.predict(
            source  = frame,
            conf    = args.conf,
            device  = 0,
            verbose = False,
            imgsz   = args.imgsz,
        )

        # Draw detections
        for result in results:
            for box in result.boxes:
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                conf            = float(box.conf[0])
                class_id        = int(box.cls[0])
                class_name      = model.names[class_id]
                label           = f"{class_name} {conf:.2f}"

                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 200, 0), 2)
                (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 1)
                cv2.rectangle(frame, (x1, y1 - th - 8), (x1 + tw + 4, y1), (0, 200, 0), -1)
                cv2.putText(frame, label, (x1 + 2, y1 - 4),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)

        # Frame counter
        cv2.putText(frame, f"Frame {frame_idx}/{total}",
                    (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2)

        if writer:
            writer.write(frame)

        display = cv2.resize(frame, (args.display_w, args.display_h))
        cv2.imshow(WIN, display)

        key = cv2.waitKey(delay) & 0xFF
        if key == ord('q'):
            print("Quit by user.")
            break
        elif key == ord(' '):
            cv2.waitKey(0)  # pause until space again

    cap.release()
    if writer:
        writer.release()
        print(f"Saved → {args.output}")
    cv2.destroyAllWindows()
    print("Done.")


if __name__ == "__main__":
    main()