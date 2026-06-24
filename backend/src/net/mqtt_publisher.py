import time
import json
import base64
import numpy as np
from PIL import Image
import paho.mqtt.client as mqtt

from src.core.encrypt import encrypt_image
from src.core.utils import image_to_png_bytes, png_bytes_to_base64

# ---------- CONFIG ----------
BROKER = "localhost"
TOPIC = "iot/image"

# ---------- LOAD SAMPLE ----------
img = Image.open("datasets/pepper.png").convert("RGB")
img_np = np.asarray(img)

cipher, meta = encrypt_image(img_np)

# Serialize payload
payload = {
    "cipher": png_bytes_to_base64(image_to_png_bytes(cipher)),
    "meta": meta
}

# Convert to JSON string
msg = json.dumps(payload)

# ---------- MQTT PUBLISH ----------
client = mqtt.Client(protocol=mqtt.MQTTv5)

client.connect(BROKER)

print("[MQTT] Sending encrypted image...")
client.publish(TOPIC, msg)
client.disconnect()

print("[MQTT] Done.")
