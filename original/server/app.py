import tensorflow as tf
import numpy as np
import os
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS # <--- IMPORT CORS
from PIL import Image
import io
import cv2

# --- Flask App Initialization ---
app = Flask(__name__)
CORS(app) # <--- ENABLE CORS FOR ALL ROUTES AND ALL ORIGINS BY DEFAULT

# For more specific control, you can do:
# CORS(app, resources={r"/predict": {"origins": "http://localhost:5173"}})
# This would only allow requests to /predict from your React app's origin.
# For development, allowing all origins with CORS(app) is often easiest.

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static/uploads')
GRAD_CAM_FOLDER = os.path.join(BASE_DIR, 'static/grad_cam_outputs')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(GRAD_CAM_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['GRAD_CAM_FOLDER'] = GRAD_CAM_FOLDER

# --- Model Loading and Configuration ---
IMG_HEIGHT = 224
IMG_WIDTH = 224
TARGET_CLASSES = ['Target_Normal', 'Target_Pneumonia', 'Target_Tuberculosis', 
                  'Target_COVID-19', 'Target_Lung_Cancer_Signs', 'Target_COPD_Signs']
NUM_CLASSES = len(TARGET_CLASSES)

MODEL_PATH = 'best_model_7epochs.keras' 
LOADED_MODEL = None

def load_model_on_startup():
    global LOADED_MODEL
    if os.path.exists(MODEL_PATH):
        print(f"Loading model from: {MODEL_PATH}")
        try:
            LOADED_MODEL = tf.keras.models.load_model(MODEL_PATH)
            print("Model loaded successfully.")
            # LOADED_MODEL.summary() # Optional: can be noisy on every start
        except Exception as e:
            print(f"Error loading Keras model: {e}")
            LOADED_MODEL = None
    else:
        print(f"Model file not found at {MODEL_PATH}")

# --- Image Preprocessing ---
def preprocess_image_for_model(image_bytes):
    try:
        img_tensor = tf.io.decode_image(image_bytes, channels=3, expand_animations=False)
        img_tensor.set_shape([None, None, 3]) # Ensure shape is known for resize
    except Exception as e:
        print(f"TF decode_image failed: {e}, falling back to PIL.")
        pil_image = Image.open(io.BytesIO(image_bytes)).convert('RGB')
        img_tensor = tf.convert_to_tensor(np.array(pil_image), dtype=tf.uint8)
        
    img_resized = tf.image.resize(img_tensor, [IMG_HEIGHT, IMG_WIDTH])
    img_normalized = img_resized / 255.0
    return img_normalized # Only need normalized for prediction input directly

# --- Grad-CAM Function ---
def get_grad_cam_heatmap(model, img_array_preprocessed_batch, last_conv_layer_name, class_index):
    grad_model = tf.keras.models.Model(
        [model.inputs], [model.get_layer(last_conv_layer_name).output, model.output]
    )
    with tf.GradientTape() as tape:
        last_conv_layer_output, preds_logits = grad_model(img_array_preprocessed_batch)
        class_channel_logit = preds_logits[:, class_index] 
    grads = tape.gradient(class_channel_logit, last_conv_layer_output)
    pooled_grads = tf.reduce_mean(grads, axis=(0, 1, 2))
    last_conv_layer_output = last_conv_layer_output[0]
    heatmap = last_conv_layer_output @ pooled_grads[..., tf.newaxis]
    heatmap = tf.squeeze(heatmap)
    heatmap = tf.maximum(heatmap, 0) / (tf.math.reduce_max(heatmap) + tf.keras.backend.epsilon()) # Added epsilon
    return heatmap.numpy()

def find_last_conv_layer(model):
    for layer in reversed(model.layers):
        if isinstance(layer, tf.keras.layers.Conv2D):
            return layer.name
    if hasattr(model, 'get_layer'):
        sub_model = model
        if 'efficientnetb0' in model.name.lower() or "functional" in str(type(model.get_layer(index=1))):
            base_model_layer = model.get_layer(index=1) # Often the base model
            if hasattr(base_model_layer, 'layers'): # Check if it's a model itself
                for layer in reversed(base_model_layer.layers):
                    if isinstance(layer, tf.keras.layers.Conv2D):
                        return base_model_layer.name + '/' + layer.name 
    return None

# --- API Endpoint for Prediction ---
@app.route('/predict', methods=['POST'])
def predict():
    # ... (rest of your predict function as before) ...
    # (The predict function itself doesn't need CORS-specific changes, 
    #  CORS(app) handles the headers for all routes)

    # Inside your predict function, before returning jsonify:
    # Make sure processed_img_tensor is what goes into the model
    # The preprocess_image_for_model was simplified to return only the normalized image
    # So, we create the batch here.

    if LOADED_MODEL is None:
        return jsonify({'error': 'Model not loaded.'}), 500
    if 'file' not in request.files:
        return jsonify({'error': 'No file part.'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file.'}), 400

    if file:
        try:
            image_bytes = file.read()
            original_filename = file.filename
            
            processed_img_tensor = preprocess_image_for_model(image_bytes) # Get normalized image
            img_batch = tf.expand_dims(processed_img_tensor, axis=0) # Create batch
            
            logits = LOADED_MODEL.predict(img_batch)
            probabilities = tf.sigmoid(logits).numpy()[0]
            
            predictions_output = {}
            detected_diseases_text = []
            # threshold = 0.0 # Already using logit > 0.0 as threshold below
            
            max_prob_for_gradcam = -float('inf') # Use logit for selecting GradCAM class
            predicted_class_index_for_gradcam = -1
            predicted_class_name_for_gradcam = "None"

            for i, class_name in enumerate(TARGET_CLASSES):
                prob_val = probabilities[i]
                logit_val = logits[0][i]
                predictions_output[class_name] = f"{prob_val:.4f}"
                if logit_val > 0.0: # logit > 0 means prob > 0.5
                    detected_diseases_text.append(f"{class_name} (Prob: {prob_val:.2f})")
                    # For Grad-CAM, pick the one with the highest positive logit
                    if logit_val > max_prob_for_gradcam: 
                        max_prob_for_gradcam = logit_val
                        predicted_class_index_for_gradcam = i
                        predicted_class_name_for_gradcam = class_name
            
            final_prediction_text = ", ".join(detected_diseases_text) if detected_diseases_text else "No specific target diseases detected above threshold."

            grad_cam_image_url = None
            # grad_cam_image_filename = None # Not needed here

            if predicted_class_index_for_gradcam != -1:
                print(f"Generating Grad-CAM for: {predicted_class_name_for_gradcam} (index {predicted_class_index_for_gradcam})")
                last_conv_name = find_last_conv_layer(LOADED_MODEL)
                if last_conv_name:
                    print(f"Last conv layer found: {last_conv_name}")
                    # Pass the batched preprocessed image to Grad-CAM
                    heatmap = get_grad_cam_heatmap(LOADED_MODEL, img_batch, last_conv_name, predicted_class_index_for_gradcam)
                    
                    pil_img_original = Image.open(io.BytesIO(image_bytes)).convert('RGB')
                    pil_img_resized_for_display = pil_img_original.resize((IMG_WIDTH, IMG_HEIGHT))
                    original_img_for_cv2 = cv2.cvtColor(np.array(pil_img_resized_for_display), cv2.COLOR_RGB2BGR)

                    heatmap_resized = cv2.resize(heatmap, (original_img_for_cv2.shape[1], original_img_for_cv2.shape[0]))
                    heatmap_colored = cv2.applyColorMap(np.uint8(255 * heatmap_resized), cv2.COLORMAP_JET)
                    
                    superimposed_img = cv2.addWeighted(original_img_for_cv2, 0.6, heatmap_colored, 0.4, 0)
                    
                    base, ext = os.path.splitext(original_filename)
                    # Use a simpler filename to avoid issues with special characters from original_filename
                    safe_base = "".join(c if c.isalnum() else "_" for c in base)
                    grad_cam_image_filename = f"{safe_base}_gradcam_{predicted_class_name_for_gradcam.replace('Target_','')}{ext}"
                    grad_cam_save_path = os.path.join(app.config['GRAD_CAM_FOLDER'], grad_cam_image_filename)
                    cv2.imwrite(grad_cam_save_path, superimposed_img)
                    grad_cam_image_url = f"/static/grad_cam_outputs/{grad_cam_image_filename}"
                    print(f"Grad-CAM image saved to: {grad_cam_save_path}")
                    print(f"Grad-CAM image URL: {grad_cam_image_url}")
                else:
                    print("Could not find a Conv2D layer for Grad-CAM.")

            return jsonify({
                'status': 'success',
                'predictions_text': final_prediction_text,
                'probabilities': predictions_output,
                'grad_cam_image_url': grad_cam_image_url
            })

        except Exception as e:
            print(f"Error during prediction: {e}")
            import traceback
            traceback.print_exc()
            return jsonify({'error': f'Error processing image or making prediction: {str(e)}'}), 500
    
    return jsonify({'error': 'Unknown error in file handling.'}), 500


# Route to serve static Grad-CAM images
@app.route('/static/grad_cam_outputs/<filename>')
def uploaded_grad_cam_file(filename):
    return send_from_directory(app.config['GRAD_CAM_FOLDER'], filename)

# Simple HTML Page for Upload (if templates/index.html exists)
@app.route('/', methods=['GET'])
def index():
    # Check if index.html exists in a 'templates' folder
    if os.path.exists(os.path.join(BASE_DIR, 'templates', 'index.html')):
        from flask import render_template # Import here to avoid error if no templates folder
        return render_template('index.html') 
    return "<h2>Lung Disease Detection API</h2><p>Use POST requests to /predict with an image file.</p>"

# --- Main ---
if __name__ == '__main__':
    load_model_on_startup()
    app.run(debug=True, host='0.0.0.0', port=5000)