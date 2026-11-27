"""Flask API for the retrained DenseNet121 model (same endpoints and JSON as
the 2025 server, so the React app works unchanged).

Run from this folder with densenet121_nih14.pt next to it:
    python app.py        # http://127.0.0.1:5000
"""
import io
import json
import os
import sys

import cv2
import numpy as np
import torch
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from data import FINDINGS  # noqa: E402
from model import GradCAM, build, eval_transform  # noqa: E402

BASE = os.path.dirname(os.path.abspath(__file__))
CAM_DIR = os.path.join(BASE, "static", "grad_cam_outputs")
os.makedirs(CAM_DIR, exist_ok=True)
WEIGHTS = os.environ.get("MODEL_PATH", os.path.join(BASE, "densenet121_nih14.pt"))
THRESHOLD = 0.5

app = Flask(__name__)
CORS(app)
MODEL, CAM, TF = None, None, eval_transform()


def load_model():
    global MODEL, CAM
    if not os.path.exists(WEIGHTS):
        print(f"Model file not found: {WEIGHTS}")
        return
    MODEL = build(len(FINDINGS), pretrained=False)
    MODEL.load_state_dict(torch.load(WEIGHTS, map_location="cpu"))
    MODEL.eval()
    CAM = GradCAM(MODEL)
    print("Model loaded.")


@app.route("/predict", methods=["POST"])
def predict():
    if MODEL is None:
        return jsonify({"error": "Model not loaded."}), 500
    f = request.files.get("file")
    if f is None or f.filename == "":
        return jsonify({"error": "No file uploaded."}), 400
    try:
        raw = f.read()
        img = Image.open(io.BytesIO(raw)).convert("L")
        x = TF(img).unsqueeze(0)
        with torch.no_grad():
            probs = torch.sigmoid(MODEL(x))[0].numpy()

        found = [(FINDINGS[i], p) for i, p in enumerate(probs) if p >= THRESHOLD]
        text = ", ".join(f"{n} (Prob: {p:.2f})" for n, p in sorted(found, key=lambda t: -t[1]))
        cam_url = None
        if found:
            top = int(np.argmax(probs))
            heat = CAM(x, top)
            base = cv2.cvtColor(np.array(img.resize((224, 224))), cv2.COLOR_GRAY2BGR)
            heat = cv2.applyColorMap(np.uint8(255 * cv2.resize(heat, (224, 224))), cv2.COLORMAP_JET)
            name = "".join(c if c.isalnum() else "_" for c in os.path.splitext(f.filename)[0])
            out = f"{name}_gradcam_{FINDINGS[top]}.jpg"
            cv2.imwrite(os.path.join(CAM_DIR, out), cv2.addWeighted(base, 0.6, heat, 0.4, 0))
            cam_url = f"/static/grad_cam_outputs/{out}"

        return jsonify({
            "status": "success",
            "predictions_text": text or "No finding above the threshold.",
            "probabilities": {n: f"{p:.4f}" for n, p in zip(FINDINGS, probs)},
            "grad_cam_image_url": cam_url,
            "note": "Research prototype, not for diagnosis.",
        })
    except Exception as e:  # report the problem to the app instead of crashing
        return jsonify({"error": f"Could not process the image: {e}"}), 500


@app.route("/static/grad_cam_outputs/<path:name>")
def gradcam_file(name):
    return send_from_directory(CAM_DIR, name)


@app.route("/")
def index():
    return "<h2>Chest X-ray API</h2><p>POST an image to /predict. Research prototype, not for diagnosis.</p>"


if __name__ == "__main__":
    load_model()
    app.run(host="0.0.0.0", port=5000)
