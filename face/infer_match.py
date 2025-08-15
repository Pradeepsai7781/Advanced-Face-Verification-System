import argparse
import numpy as np
import cv2
import os
import sys
from tensorflow.keras.applications.xception import Xception, preprocess_input
from tensorflow.keras.preprocessing import image
from sklearn.metrics.pairwise import cosine_similarity

# Load Xception model without top layer
model = Xception(weights='imagenet', include_top=False, pooling='avg')

def extract_features(img_path):
    """Load image, preprocess, and extract features."""
    img = image.load_img(img_path, target_size=(299, 299))
    img_array = image.img_to_array(img)
    img_array = np.expand_dims(img_array, axis=0)
    img_array = preprocess_input(img_array)
    features = model.predict(img_array)
    return features.flatten()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Face Matching using Xception")
    parser.add_argument("--selfie", required=True, help="Path to selfie image")
    parser.add_argument("--idface", required=True, help="Path to ID face image")
    args = parser.parse_args()

    # Extract features for both images
    feat1 = extract_features(args.selfie)
    feat2 = extract_features(args.idface)

    # Compute cosine similarity
    similarity = cosine_similarity([feat1], [feat2])[0][0]
    print(f"Cosine Similarity: {similarity:.4f}")

    # Decision threshold
    threshold = 0.8
    if similarity >= threshold:
        print("Match: YES")
    else:
        print("Match: NO")
