"""
Simplified Face Verification System
Windows-compatible version using OpenCV and scikit-learn
"""

import cv2
import numpy as np
from PIL import Image
import os
from typing import Tuple, Optional, List
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.feature_extraction import image as skimage
import pickle

class SimpleFaceVerifier:
    def __init__(self, model_path: str = None):
        """
        Initialize the face verifier
        
        Args:
            model_path: Path to pre-trained face recognition model (optional)
        """
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        self.eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')
        
        # Load pre-trained model if available
        self.model = None
        if model_path and os.path.exists(model_path):
            try:
                with open(model_path, 'rb') as f:
                    self.model = pickle.load(f)
                print(f"✅ Loaded pre-trained model from {model_path}")
            except Exception as e:
                print(f"⚠️  Could not load model from {model_path}: {e}")
    
    def extract_face(self, image_path: str, target_size: Tuple[int, int] = (160, 160)) -> Optional[np.ndarray]:
        """
        Extract face from image using OpenCV
        
        Args:
            image_path: Path to the image file
            target_size: Target size for the extracted face
            
        Returns:
            Extracted face as numpy array or None if no face found
        """
        try:
            # Read image
            if isinstance(image_path, str):
                image = cv2.imread(image_path)
            else:
                image = image_path
                
            if image is None:
                print(f"❌ Could not read image: {image_path}")
                return None
            
            # Convert to grayscale for face detection
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Detect faces
            faces = self.face_cascade.detectMultiScale(
                gray, 
                scaleFactor=1.1, 
                minNeighbors=5, 
                minSize=(30, 30)
            )
            
            if len(faces) == 0:
                print("❌ No face detected in the image")
                return None
            
            # Get the largest face
            largest_face = max(faces, key=lambda x: x[2] * x[3])
            x, y, w, h = largest_face
            
            # Extract face region
            face = gray[y:y+h, x:x+w]
            
            # Resize to target size
            face = cv2.resize(face, target_size)
            
            # Normalize pixel values
            face = face.astype(np.float32) / 255.0
            
            return face
            
        except Exception as e:
            print(f"❌ Error extracting face: {e}")
            return None
    
    def extract_features(self, face_image: np.ndarray) -> np.ndarray:
        """
        Extract features from face image using simple methods
        
        Args:
            face_image: Face image as numpy array
            
        Returns:
            Feature vector
        """
        try:
            # Method 1: Histogram of Oriented Gradients (HOG)
            hog_features = self._extract_hog_features(face_image)
            
            # Method 2: Local Binary Patterns (LBP)
            lbp_features = self._extract_lbp_features(face_image)
            
            # Method 3: Color histogram (if color image)
            color_features = self._extract_color_features(face_image)
            
            # Combine all features
            features = np.concatenate([hog_features, lbp_features, color_features])
            
            # Normalize features
            features = (features - np.mean(features)) / (np.std(features) + 1e-8)
            
            return features
            
        except Exception as e:
            print(f"❌ Error extracting features: {e}")
            return np.array([])
    
    def _extract_hog_features(self, image: np.ndarray) -> np.ndarray:
        """Extract HOG features"""
        try:
            # Simple gradient features
            grad_x = cv2.Sobel(image, cv2.CV_64F, 1, 0, ksize=3)
            grad_y = cv2.Sobel(image, cv2.CV_64F, 0, 1, ksize=3)
            
            # Calculate magnitude and orientation
            magnitude = np.sqrt(grad_x**2 + grad_y**2)
            orientation = np.arctan2(grad_y, grad_x)
            
            # Create histogram bins
            bins = np.linspace(-np.pi, np.pi, 9)
            hist, _ = np.histogram(orientation, bins=bins, weights=magnitude)
            
            return hist
        except:
            return np.zeros(8)
    
    def _extract_lbp_features(self, image: np.ndarray) -> np.ndarray:
        """Extract Local Binary Pattern features"""
        try:
            # Simple LBP implementation
            height, width = image.shape
            lbp = np.zeros((height-2, width-2), dtype=np.uint8)
            
            for i in range(1, height-1):
                for j in range(1, width-1):
                    center = image[i, j]
                    code = 0
                    
                    # 8-neighbor LBP
                    neighbors = [
                        image[i-1, j-1], image[i-1, j], image[i-1, j+1],
                        image[i, j+1], image[i+1, j+1], image[i+1, j],
                        image[i+1, j-1], image[i, j-1]
                    ]
                    
                    for k, neighbor in enumerate(neighbors):
                        if neighbor >= center:
                            code |= (1 << k)
                    
                    lbp[i-1, j-1] = code
            
            # Create histogram
            hist, _ = np.histogram(lbp, bins=256, range=(0, 256))
            return hist[:32]  # Return first 32 bins for efficiency
            
        except:
            return np.zeros(32)
    
    def _extract_color_features(self, image: np.ndarray) -> np.ndarray:
        """Extract color histogram features"""
        try:
            # For grayscale images, use intensity histogram
            hist, _ = np.histogram(image, bins=16, range=(0, 1))
            return hist
        except:
            return np.zeros(16)
    
    def calculate_similarity(self, features1: np.ndarray, features2: np.ndarray) -> float:
        """
        Calculate similarity between two feature vectors
        
        Args:
            features1: First feature vector
            features2: Second feature vector
            
        Returns:
            Similarity score between 0 and 1
        """
        try:
            if features1.size == 0 or features2.size == 0:
                return 0.0
            
            # Ensure same length
            min_length = min(len(features1), len(features2))
            features1 = features1[:min_length]
            features2 = features2[:min_length]
            
            # Calculate cosine similarity
            similarity = cosine_similarity(
                features1.reshape(1, -1), 
                features2.reshape(1, -1)
            )[0, 0]
            
            # Convert from [-1, 1] to [0, 1] range
            similarity = (similarity + 1) / 2
            
            return float(similarity)
            
        except Exception as e:
            print(f"❌ Error calculating similarity: {e}")
            return 0.0
    
    def verify_faces(self, selfie_path: str, id_card_path: str, threshold: float = 0.6) -> Tuple[bool, float, dict]:
        """
        Verify if two faces match
        
        Args:
            selfie_path: Path to selfie image
            id_card_path: Path to ID card image
            threshold: Similarity threshold for verification
            
        Returns:
            Tuple of (is_match, similarity_score, details)
        """
        try:
            # Extract faces
            selfie_face = self.extract_face(selfie_path)
            id_face = self.extract_face(id_card_path)
            
            if selfie_face is None or id_face is None:
                return False, 0.0, {"error": "Could not extract faces from one or both images"}
            
            # Extract features
            selfie_features = self.extract_features(selfie_face)
            id_features = self.extract_features(id_face)
            
            if selfie_features.size == 0 or id_features.size == 0:
                return False, 0.0, {"error": "Could not extract features from one or both faces"}
            
            # Calculate similarity
            similarity = self.calculate_similarity(selfie_features, id_features)
            
            # Determine match
            is_match = similarity >= threshold
            
            details = {
                "selfie_face_size": selfie_face.shape,
                "id_face_size": id_face.shape,
                "selfie_features_length": len(selfie_features),
                "id_features_length": len(id_features),
                "threshold": threshold,
                "verification_method": "OpenCV + scikit-learn"
            }
            
            return is_match, similarity, details
            
        except Exception as e:
            print(f"❌ Error in face verification: {e}")
            return False, 0.0, {"error": str(e)}
    
    def save_model(self, model_path: str) -> bool:
        """Save the trained model"""
        try:
            with open(model_path, 'wb') as f:
                pickle.dump(self.model, f)
            print(f"✅ Model saved to {model_path}")
            return True
        except Exception as e:
            print(f"❌ Error saving model: {e}")
            return False

def main():
    """Test the face verifier"""
    print("🔐 Simple Face Verification System")
    print("=" * 40)
    
    # Initialize verifier
    verifier = SimpleFaceVerifier()
    
    # Test with sample images if available
    test_images = [
        ("static/sai_selfie_20250814012015.jpg", "static/sai_idface_20250814012015.jpg"),
        ("static/guru_selfie_20250814121623.jpg", "static/guru_idface_20250814121623.jpg")
    ]
    
    for selfie_path, id_path in test_images:
        if os.path.exists(selfie_path) and os.path.exists(id_path):
            print(f"\n🔍 Testing: {os.path.basename(selfie_path)} vs {os.path.basename(id_path)}")
            
            is_match, similarity, details = verifier.verify_faces(selfie_path, id_path, threshold=0.6)
            
            print(f"   Match: {'✅ YES' if is_match else '❌ NO'}")
            print(f"   Similarity: {similarity:.3f}")
            print(f"   Details: {details}")
        else:
            print(f"\n⚠️  Test images not found: {selfie_path}, {id_path}")

if __name__ == "__main__":
    main()
