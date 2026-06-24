import json
import os
import datetime
import numpy as np
from PIL import Image
import base64
import paho.mqtt.client as mqtt

# ===== Import Decryption + Utils =====
try:
    from backend.src.core.decrypt import decrypt_image
    from backend.src.core.utils import png_bytes_to_image, save_image
except ModuleNotFoundError:
    from src.core.decrypt import decrypt_image
    from src.core.utils import png_bytes_to_image, save_image


BROKER = "localhost"
PORT = 1883
TOPIC = "iot/image"

STATUS_FILE = "backend/results/network/mqtt_status.json"
OUTPUT_PATH = "backend/results/network/mqtt_received.png"


# ============================================================
# MQTT CALLBACKS
# ============================================================

def on_connect(client, userdata, flags, rc, properties=None):
    if rc == 0:
        print("🔌 Connected to MQTT broker ✔")
        client.subscribe(TOPIC)
        print(f"📡 Subscribed to topic: {TOPIC}")
    else:
        print("❌ Failed to connect to MQTT broker. Code:", rc)


def on_message(client, userdata, msg):
    print("\n🛰 MQTT message received!")

    try:
        payload = json.loads(msg.payload.decode())
        process_payload(payload)
    except Exception as e:
        print("❌ Error decoding MQTT payload:", e)


# ============================================================
# PROCESS RECEIVED PAYLOAD (DECRYPT + SAVE + UPDATE STATUS)
# ============================================================

def process_payload(payload):
    try:
        # Extract cipher image (base64 PNG)
        cipher_b64 = payload["cipher"]
        cipher_img = png_bytes_to_image(cipher_b64)

        # Extract metadata for decryption
        meta = payload["meta"]

        # ===== Decrypt =====
        decrypted = decrypt_image(cipher_img, meta)

        # ===== Save decrypted result =====
        os.makedirs("backend/results/network", exist_ok=True)
        save_image(OUTPUT_PATH, decrypted)

        print(f"🖼 Decrypted image saved: {OUTPUT_PATH}")

        # ===== Update status file =====
        update_status()

    except Exception as e:
        print("❌ Error processing payload:", e)


# ============================================================
# UPDATE MQTT STATUS JSON
# ============================================================

def update_status():
    try:
        if os.path.exists(STATUS_FILE):
            with open(STATUS_FILE, "r", encoding="utf-8") as f:
                prev = json.load(f)
            count = prev.get("total_received", 0) + 1
        else:
            count = 1
    except:
        count = 1

    status = {
        "last_message": datetime.datetime.utcnow().isoformat() + "Z",
        "total_received": count
    }

    with open(STATUS_FILE, "w", encoding="utf-8") as f:
        json.dump(status, f)

    print("📊 MQTT Status Updated:", status)


# ============================================================
# START SUBSCRIBER
# ============================================================

def start_subscriber():
    client = mqtt.Client(protocol=mqtt.MQTTv5)
    client.on_connect = on_connect
    client.on_message = on_message

    print("🚀 Connecting MQTT Subscriber...")
    client.connect(BROKER, PORT, 60)

    print("🔐 MQTT Subscriber running… waiting for encrypted images.")
    client.loop_forever()


if __name__ == "__main__":
    start_subscriber()
