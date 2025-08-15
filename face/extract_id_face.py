# face/extract_id_face.py
from mtcnn import MTCNN
import cv2
import os
import numpy as np

def extract_face(id_image_path, output_path, margin=0.25):
    """
    Detect the face on an ID image, expand the box by `margin` (25% default),
    crop and save to output_path (BGR image saved by cv2).
    Returns True on success, False if no face found or file missing.
    """
    if not os.path.exists(id_image_path):
        print("ID image not found:", id_image_path)
        return False

    img_bgr = cv2.imread(id_image_path)
    if img_bgr is None:
        print("Failed to read ID image (cv2.imread returned None).")
        return False

    # MTCNN expects RGB
    img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
    detector = MTCNN()
    results = detector.detect_faces(img_rgb)

    if not results:
        print("No face detected in ID image.")
        return False

    # Choose the largest detected face (robust for multiple boxes)
    best = max(results, key=lambda r: r['box'][2] * r['box'][3])
    x, y, w, h = best['box']
    # convert to floats (in case)
    x, y, w, h = int(x), int(y), int(w), int(h)

    # Expand box by margin
    cx = x + w / 2.0
    cy = y + h / 2.0
    new_w = w * (1.0 + margin)
    new_h = h * (1.0 + margin)

    x1 = int(round(cx - new_w / 2.0))
    y1 = int(round(cy - new_h / 2.0))
    x2 = int(round(cx + new_w / 2.0))
    y2 = int(round(cy + new_h / 2.0))

    H, W = img_bgr.shape[:2]
    x1 = max(0, x1); y1 = max(0, y1)
    x2 = min(W, x2); y2 = min(H, y2)
    if x1 >= x2 or y1 >= y2:
        print("Detected box invalid after margin/clipping.")
        return False

    cropped = img_bgr[y1:y2, x1:x2]
    # save cropped face (BGR)
    cv2.imwrite(output_path, cropped)
    print("Cropped face saved to:", output_path)
    return True

if __name__ == "__main__":
    import sys
    if len(sys.argv) != 3:
        print("Usage: python -m face.extract_id_face <id_image> <out_face_path>")
        sys.exit(1)
    id_img = sys.argv[1]; out = sys.argv[2]
    ok = extract_face(id_img, out)
    sys.exit(0 if ok else 1)
