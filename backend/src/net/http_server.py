from flask import Flask, request, jsonify
from flask_cors import CORS
import numpy as np
from PIL import Image
import os
import json

# ===== IMPORT CORE MODULES =====
try:
    from backend.src.core.encrypt import encrypt_image
    from backend.src.core.decrypt import decrypt_image
    from backend.src.core.utils import (
        image_to_png_bytes,
        png_bytes_to_base64,
        save_image
    )
    from backend.src.metrics.metrics import (
        compute_npcr,
        compute_uaci,
        compute_entropy,
        compute_correlation
    )
except ModuleNotFoundError:
    # fallback when running from backend/
    from src.core.encrypt import encrypt_image
    from src.core.decrypt import decrypt_image
    from src.core.utils import (
        image_to_png_bytes,
        png_bytes_to_base64,
        save_image
    )
    from src.metrics.metrics import (
        compute_npcr,
        compute_uaci,
        compute_entropy,
        compute_correlation
    )


# ===== FLASK SETUP =====
app = Flask(__name__)

CORS(app,
     supports_credentials=True,
     resources={r"/*": {"origins": "*"}},
     allow_headers=["Content-Type"],
     methods=["GET", "POST", "OPTIONS"]
)


# ===== MQTT STATUS HANDLER =====
STATUS_FILE = "backend/results/network/mqtt_status.json"

def get_mqtt_status():
    if not os.path.exists(STATUS_FILE):
        return {"last_message": None, "total_received": 0}
    try:
        with open(STATUS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"last_message": None, "total_received": 0}


@app.get("/mqtt-status")
def mqtt_status():
    return jsonify(get_mqtt_status())


# ===== SERVE LAST MQTT DECRYPTED IMAGE =====
@app.get("/mqtt-image")
def mqtt_image():
    path = "backend/results/network/mqtt_received.png"
    if not os.path.exists(path):
        return jsonify({"error": "No MQTT image received yet"}), 404

    with open(path, "rb") as f:
        data = f.read()
    b64 = png_bytes_to_base64(data)

    return jsonify({"image": f"data:image/png;base64,{b64}"})


# ===== MAIN IMAGE UPLOAD (HTTP PIPELINE) =====
@app.post("/upload")
def upload():
    if "file" not in request.files:
        return jsonify({"error": "No file found in request"}), 400

    file = request.files["file"]

    try:
        # Load image
        img = Image.open(file.stream).convert("RGB")
        img_np = np.asarray(img)

        # Encrypt
        cipher, meta = encrypt_image(img_np)

        # Decrypt
        decrypted = decrypt_image(cipher, meta)

        # Save ORIGINAL, CIPHER, DECRYPTED for analysis
        os.makedirs("backend/results/network", exist_ok=True)
        save_image("backend/results/network/http_original.png", img_np)
        save_image("backend/results/network/http_cipher.png", cipher)
        save_image("backend/results/network/http_received.png", decrypted)

        # --- SECURITY METRICS CALC ---
        cipher1, _ = encrypt_image(img_np)

        # modify one pixel to compute NPCR/UACI
        mod_np = img_np.copy()
        mod_np[0, 0, 0] = (mod_np[0, 0, 0] + 1) % 256
        cipher2, _ = encrypt_image(mod_np)

        metrics = {
            "NPCR": compute_npcr(cipher1, cipher2),
            "UACI": compute_uaci(cipher1, cipher2),
            "Entropy": compute_entropy(cipher),
            **compute_correlation(cipher)
        }

        # Convert images to base64 for UI
        orig_b64 = png_bytes_to_base64(image_to_png_bytes(img_np))
        cipher_b64 = png_bytes_to_base64(image_to_png_bytes(cipher))
        dec_b64 = png_bytes_to_base64(image_to_png_bytes(decrypted))

        # Return JSON Payload
        return jsonify({
            "original": f"data:image/png;base64,{orig_b64}",
            "cipher": f"data:image/png;base64,{cipher_b64}",
            "decrypted": f"data:image/png;base64,{dec_b64}",
            "metrics": metrics
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500
@app.get("/histogram")
def histogram():
    import numpy as np
    import os
    from PIL import Image

    orig_path = "backend/results/network/http_original.png"
    cipher_path = "backend/results/network/http_cipher.png"

    if not os.path.exists(orig_path) or not os.path.exists(cipher_path):
        return jsonify({"error": "Upload an image first"}), 404

    orig = np.asarray(Image.open(orig_path).convert("RGB"))
    cipher = np.asarray(Image.open(cipher_path).convert("RGB"))

    def compute_hist(img):
        hist = {}
        for i, c in enumerate(["R", "G", "B"]):
            h, _ = np.histogram(img[:, :, i], bins=256, range=(0, 256))
            hist[c] = h.tolist()
        return hist

    return jsonify({
        "original": compute_hist(orig),
        "cipher": compute_hist(cipher)
    })

@app.route("/upload", methods=["OPTIONS"])
def upload_options():
    return jsonify({"status": "OK"}), 200

if __name__ == "__main__":
    app.run(port=5000, debug=True)
