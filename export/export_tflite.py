
from face.xception_encoder import build_xception_encoder
import tensorflow as tf

def export_tflite(out_path='face_encoder.tflite'):
    model = build_xception_encoder(input_size=299)
    converter = tf.lite.TFLiteConverter.from_keras_model(model)
    # default optimizations (post-training)
    converter.optimizations = [tf.lite.Optimize.DEFAULT]
    tflite_model = converter.convert()
    with open(out_path, 'wb') as f:
        f.write(tflite_model)
    print(f'Wrote {out_path}')

if __name__ == '__main__':
    export_tflite()
