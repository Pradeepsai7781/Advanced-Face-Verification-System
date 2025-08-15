
import tensorflow as tf

def build_xception_encoder(input_size=299, emb_dim=2048):
    """Returns a Keras model that maps (H,W,3) -> embedding (pool features).
    The model uses Xception (imagenet weights) as a frozen feature extractor."""
    base = tf.keras.applications.Xception(
        weights='imagenet',
        include_top=False,
        pooling='avg',
        input_shape=(input_size, input_size, 3)
    )
    base.trainable = False
    inputs = tf.keras.Input(shape=(input_size, input_size, 3))
    x = tf.keras.applications.xception.preprocess_input(inputs)
    outputs = base(x)
    model = tf.keras.Model(inputs, outputs, name="xception_encoder")
    return model

if __name__ == '__main__':
    m = build_xception_encoder()
    print(m.summary())
