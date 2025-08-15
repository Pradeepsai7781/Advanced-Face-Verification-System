# verify.py  (place at project root)
import argparse
import os
import numpy as np
from face.extract_id_face import extract_face
from face.infer_match import extract_features  # uses the Xception-based model

def l2_normalize(x):
    return x / np.linalg.norm(x)

def compute_cosine(a, b):
    a_n = l2_normalize(a)
    b_n = l2_normalize(b)
    return float(np.dot(a_n, b_n))

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Verify selfie vs ID card image end-to-end")
    parser.add_argument("--selfie", required=True, help="path to selfie image (jpg/png)")
    parser.add_argument("--idcard", required=True, help="path to full ID card image")
    parser.add_argument("--cropped_out", default="data/id_cards/id_face.jpg",
                        help="where to save the cropped ID face")
    parser.add_argument("--threshold", type=float, default=0.80,
                        help="cosine threshold for match decision (default 0.80)")
    args = parser.parse_args()

    # 1) Extract ID face
    ok = extract_face(args.idcard, args.cropped_out)
    if not ok:
        print("Failed to extract face from ID. Check the ID image quality / lighting.")
        raise SystemExit(1)

    # 2) Extract features (selfie and cropped id face)
    feat_selfie = extract_features(args.selfie)
    feat_id = extract_features(args.cropped_out)

    # 3) Compute cosine similarity and decision
    sim = compute_cosine(feat_selfie, feat_id)
    print(f"Cosine Similarity: {sim:.4f}")
    if sim >= args.threshold:
        print("Match: YES")
    else:
        print("Match: NO")
