from flask import Flask, request, jsonify
from PIL import Image
import io

app = Flask(__name__)

@app.route('/', methods=['POST'])
def verify_identity():
    # Get uploaded files
    selfie_file = request.files.get('selfie')
    id_card_file = request.files.get('id_card')

    if not selfie_file or not id_card_file:
        return jsonify({'error': 'Please upload both selfie and id_card'}), 400

    # Load images (you can replace with your face matching code)
    selfie_img = Image.open(io.BytesIO(selfie_file.read()))
    id_card_img = Image.open(io.BytesIO(id_card_file.read()))

    # Dummy response for now
    return jsonify({
        "status": "success",
        "message": "Files received successfully",
        "selfie_size": selfie_img.size,
        "id_card_size": id_card_img.size
    })

if __name__ == '__main__':
    app.run(debug=True)
