import os

import cv2
import numpy as np

class PortraitExtractor:
    def __init__(self):
        # for demo we use a simple face detector via OpenCV's cascade (if available)
        cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        if os.path.exists(cascade_path):
            self.detector = cv2.CascadeClassifier(cascade_path)
        else:
            self.detector = None

    def extract_box(self, image):
        """Return a bounding box (x,y,w,h) for the largest detected face in the image.
           If no face detected, returns the center crop box.
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        faces = []
        if self.detector is not None:
            faces = self.detector.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=4)
        if len(faces) > 0:
            # pick largest
            faces = sorted(faces, key=lambda r: r[2]*r[3], reverse=True)
            x,y,w,h = faces[0]
            return (x,y,w,h)
        # fallback: center box
        H,W = image.shape[:2]
        w = int(W*0.3); h = int(H*0.4)
        x = W//2 - w//2; y = H//2 - h//2
        return (x,y,w,h)

if __name__ == '__main__':
    print('PortraitExtractor ready.')
