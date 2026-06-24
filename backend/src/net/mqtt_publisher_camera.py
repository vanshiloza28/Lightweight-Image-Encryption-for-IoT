import cv2
import time
import json
import base64
import numpy as np
import paho.mqtt.client as mqtt

from src.core.encrypt import encrypt_image
from src.core.utils import image_to_png_bytes

BROKER = "localhost"
PORT = 1883
TOPIC = "iot/image"

client = mqtt.Client(protocol=mqtt.MQTTv5)
client.connect(BROKER, PORT, 60)

# FIX: Use CAP_DSHOW backend
cam = cv2.VideoCapture(0, cv2.CAP_DSHOW)  # change 0 -> 1 if needed
if not cam.isOpened():
    print("❌ ERROR: Camera not detected")
    exit()

print("📡 FAST encrypted camera stream started...")

while True:
    ret, frame = cam.read()
    if not ret:
        print("⚠️ Frame not available, skipping...")
        time.sleep(0.02)
        continue
    
    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    try:
        cipher, meta = encrypt_image(np.asarray(frame))
    except Exception as e:
        print("❌ Encryption error:", e)
        continue

    try:
        cipher_bytes = image_to_png_bytes(cipher)
        cipher_b64 = base64.b64encode(cipher_bytes).decode("utf-8")
    except Exception as e:
        print(" Encoding error:", e)
        continue

    payload = json.dumps({"cipher": cipher_b64, "meta": meta})
    client.publish(TOPIC, payload)

    time.sleep(0.15)  # 6-7 FPS

cam.release()
client.disconnect()
