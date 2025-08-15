
from PIL import Image
import numpy as np

def load_and_preprocess(path, target_size=(299,299)):
    img = Image.open(path).convert('RGB')
    img = img.resize(target_size)
    arr = np.array(img).astype('float32')
    return np.expand_dims(arr, axis=0)
