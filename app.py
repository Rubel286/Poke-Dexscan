import numpy as np
import os
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'  # Suppress TensorFlow warnings
try:
    import pillow_avif  # For AVIF support
except ImportError:
    print("AVIF support not enabled. Install pillow-avif-plugin for AVIF images.")
try:
    from wand.image import Image as WandImage  # For fallback image processing
except ImportError:
    print("Wand not installed. Some exotic formats may fail.")
from PIL import Image
import tensorflow as tf
from tensorflow.keras.preprocessing import image
from flask import Flask, request, jsonify, send_from_directory
from pokedex_data import POKEDEX_DATA
import io
import mimetypes
import time
from concurrent.futures import ThreadPoolExecutor, TimeoutError
try:
    from rembg import remove  # For background removal
except ImportError:
    print("rembg not installed. Backgrounds will not be removed.")
    remove = None
import logging

app = Flask(__name__, static_folder='frontend', static_url_path='/static')

# Setup logging
logging.basicConfig(filename='pokedex.log', level=logging.INFO, format='%(asctime)s %(levelname)s: %(message)s')

# --- MODEL LOADING ---
MODEL_PATH = "pokemon_cnn_model.h5"
CLASSES_PATH = "pokemon_classes.npy"
try:
    model = tf.keras.models.load_model(MODEL_PATH)
    class_names = np.load(CLASSES_PATH, allow_pickle=True)
except (FileNotFoundError, IOError):
    print("Model files not found. Please run train_cnn_model.py first.")
    exit()

def preprocess_image(img):
    """Preprocess image for prediction."""
    img_resized = img.resize((128, 128))
    img_array = image.img_to_array(img_resized)
    img_array_expanded = np.expand_dims(img_array, axis=0)
    return img_array_expanded / 255.0

def open_image_with_fallback(file_content, filename):
    """Attempt to open image with Pillow, fall back to Wand if needed."""
    img_file = io.BytesIO(file_content)
    try:
        img = Image.open(img_file).convert('RGB')
        logging.info(f"Image opened with Pillow: {img.size}, mode: {img.mode}")
        return img
    except Exception as e:
        logging.warning(f"Pillow failed: {e}. Trying Wand...")
        if 'WandImage' not in globals():
            raise ValueError("Unsupported image format and Wand not available. Install wand and ImageMagick.")
        try:
            with WandImage(blob=file_content) as wand_img:
                wand_img.transform_colorspace('srgb')
                img = Image.open(io.BytesIO(wand_img.make_blob('png'))).convert('RGB')
                logging.info(f"Image opened with Wand: {img.size}, mode: {img.mode}")
                return img
        except Exception as wand_e:
            raise ValueError(f"Failed to open image: {e} (Pillow), {wand_e} (Wand). Ensure it's a valid image.")

def predict_pokemon_inner(img_file):
    """Inner function for prediction with timeout."""
    start_time = time.time()
    file_content = img_file.read()
    file_size = len(file_content)
    logging.info(f"Uploaded file size: {file_size} bytes")
    if file_size == 0:
        raise ValueError("Uploaded file is empty.")
    
    # Guess MIME type
    mime_type, _ = mimetypes.guess_type(img_file.filename)
    logging.info(f"Guessed MIME type: {mime_type}")
    
    # Log first 10 bytes as hex for format check
    first_bytes = ' '.join(f'{b:02x}' for b in file_content[:10])
    logging.info(f"First 10 bytes (hex): {first_bytes}")
    
    # Open image with fallback
    img = open_image_with_fallback(file_content, img_file.filename)
    
    # Remove background if rembg is available
    if remove:
        try:
            img_no_bg = remove(img)
            img = Image.frombytes('RGB', img_no_bg.size, img_no_bg.rgb) if len(img_no_bg.shape) == 3 else Image.frombytes('RGBA', img_no_bg.size, img_no_bg.tobytes()).convert('RGB')
            logging.info("Background removed successfully")
        except Exception as e:
            logging.warning(f"Background removal failed: {e}. Proceeding with original image.")
    
    # Preprocess and predict
    img_preprocessed = preprocess_image(img)
    prediction = model.predict(img_preprocessed)
    predicted_class_index = np.argmax(prediction, axis=1)[0]
    confidence = float(np.max(prediction))
    predicted_pokemon_name = class_names[predicted_class_index]
    
    logging.info(f"Prediction took {time.time() - start_time:.2f} seconds")
    return predicted_pokemon_name, confidence

def predict_pokemon(img_file):
    """Predict with timeout."""
    with ThreadPoolExecutor() as executor:
        future = executor.submit(predict_pokemon_inner, img_file)
        try:
            return future.result(timeout=10)  # 10-second timeout
        except TimeoutError:
            logging.error("Prediction timed out")
            raise ValueError("Prediction timed out. Try a simpler image.")

# --- ROUTES ---
@app.route('/')
def index():
    return send_from_directory('frontend', 'index.html')

@app.route('/list')
def pokemon_list():
    return send_from_directory('frontend', 'list.html')

@app.route('/api/pokemon')
def get_pokemon():
    return jsonify(POKEDEX_DATA)

@app.route('/predict', methods=['POST'])
def predict():
    if 'file' not in request.files:
        logging.error("No file part in request")
        return jsonify({'error': 'No file part'})
    file = request.files['file']
    if file.filename == '':
        logging.error("No selected file")
        return jsonify({'error': 'No selected file'})
    if file:
        try:
            predicted_name, confidence = predict_pokemon(file)
            data = POKEDEX_DATA.get(predicted_name, POKEDEX_DATA.get("Pikachu", {}))
            logging.info(f"Predicted: {predicted_name} with confidence {confidence:.2f}")
            return jsonify({
                'name': predicted_name,
                'confidence': confidence,
                'description': data.get('description', 'No description available.'),
                'type': data.get('type', []),
                'location': data.get('location', 'Unknown'),
                'evolutions': data.get('evolutions', []),
                'image_url': data.get('image_url', '')
            })
        except ValueError as ve:
            logging.error(f"Prediction error: {ve}")
            return jsonify({'error': str(ve)})
        except Exception as e:
            logging.error(f"Prediction failed: {e}")
            return jsonify({'error': f'Prediction failed: {str(e)}. Try a different image.'})

if __name__ == '__main__':
    print("Starting Flask server...")
    print("Server running at http://127.0.0.1:5000")
    app.run(debug=True, use_reloader=False, host='127.0.0.1', port=5000)
