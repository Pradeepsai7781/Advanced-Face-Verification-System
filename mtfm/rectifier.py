
import numpy as np
import cv2

class IDCardRectifier:
    def __init__(self):
        pass

    def rectify_by_corners(self, image, corners, output_size=(800, 500)):
        """Apply homography to warp corners -> rectangle.
        corners: list/array of 4 (x,y) points in image pixel coords in order.
        output_size: (width, height) of output rectified image.
        Returns rectified image (numpy array).
        """
        if len(corners) != 4:
            raise ValueError('corners must have 4 points')

        src = np.array(corners, dtype=np.float32)
        w, h = output_size
        dst = np.array([[0,0],[w-1,0],[w-1,h-1],[0,h-1]], dtype=np.float32)
        M = cv2.getPerspectiveTransform(src, dst)
        warped = cv2.warpPerspective(image, M, (w, h))
        return warped

if __name__ == '__main__':
    print('IDCardRectifier helper ready.')
