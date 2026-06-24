from backend.src.core.utils import load_image
from backend.src.core.encrypt import encrypt_image
from backend.src.metrics.metrics import (
    compute_npcr, compute_uaci, compute_entropy, compute_correlation, save_metrics
)

def main():
    img = load_image("E:\Lightweight-IoT-Image-Encryption\\backend\datasets\pepper.png")

    cipher1, meta1 = encrypt_image(img)
    cipher2, meta2 = encrypt_image(img)  # re-encrypt for differential test

    npcr = compute_npcr(cipher1, cipher2)
    uaci = compute_uaci(cipher1, cipher2)
    entropy = compute_entropy(cipher1)
    corr = compute_correlation(cipher1)

    metrics = {
        "NPCR": npcr,
        "UACI": uaci,
        "Entropy": entropy,
        **corr
    }

    print(metrics)
    save_metrics("backend/results/metrics.csv", metrics)

if __name__ == "__main__":
    main()
