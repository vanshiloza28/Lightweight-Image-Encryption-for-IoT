import argparse
import json
import os
import time
import random
from pathlib import Path

import numpy as np

# --- flexible imports: try with '' prefix, else without ---
try:
    from src.core.utils import (
        load_image,
        save_image,
        image_to_png_bytes,
        png_bytes_to_image,
        png_bytes_to_base64,
        base64_to_png_bytes,
        ensure_block_compatible,
    )
    from src.core.encrypt import encrypt_image
    from src.core.decrypt import decrypt_image
    from src.metrics.metrics import (
        compute_npcr,
        compute_uaci,
        compute_entropy,
        compute_correlation,
        save_metrics,
    )
except ModuleNotFoundError:
    from src.core.utils import (
        load_image,
        save_image,
        image_to_png_bytes,
        png_bytes_to_image,
        png_bytes_to_base64,
        base64_to_png_bytes,
        ensure_block_compatible,
    )
    from src.core.encrypt import encrypt_image
    from src.core.decrypt import decrypt_image
    from src.metrics.metrics import (
        compute_npcr,
        compute_uaci,
        compute_entropy,
        compute_correlation,
        save_metrics,
    )


# ------------ fake network layer (latency simulator) ------------ #
def simulate_network_send(payload: dict) -> tuple[str, float, float]:
    """
    Simulate sending JSON payload over network.

    Returns:
        serialized_json (str),
        latency_ms (one way),
        rtt_ms (round trip)
    """
    serialized = json.dumps(payload)
    latency_ms = random.uniform(5.0, 30.0)  # fake one-way latency
    t0 = time.perf_counter()
    time.sleep(latency_ms / 1000.0)
    t1 = time.perf_counter()
    rtt_ms = (t1 - t0) * 1000.0
    return serialized, latency_ms, rtt_ms


# ------------ core integration runner ------------ #
def run_integration(input_path: str, block_size: int = 8) -> dict:
    """
    Full pipeline:
      load -> pad -> encrypt -> serialize -> network sim ->
      deserialize -> decrypt -> validate -> metrics -> save artifacts

    Returns:
        summary dict with timings, network metrics, validation, NPCR/UACI/etc.
    """

    # base dir = project root (two levels up from this file)
    base_dir = Path(__file__).resolve().parents[2]
    results_dir = base_dir / "results" / "integration"

    results_dir.mkdir(parents=True, exist_ok=True)

    # 1) load image
    img_path = Path(input_path)
    if not img_path.is_absolute():
        img_path = base_dir / input_path if (base_dir / input_path).exists() \
                   else base_dir / input_path
    if not img_path.exists():
        raise FileNotFoundError(f"Sample image not found: {img_path}")

    original = load_image(str(img_path))

    # save original for inspection
    save_image(str(results_dir / "original.png"), original)

    # pad
    padded, orig_shape = ensure_block_compatible(original, block_size=block_size)

    # 2) encrypt and time it
    t0 = time.perf_counter()
    cipher, meta = encrypt_image(padded, block_size=block_size)
    enc_time_ms = (time.perf_counter() - t0) * 1000.0

    save_image(str(results_dir / "cipher.png"), cipher)

    # 3) serialize to JSON (PNG + metadata)
    png_bytes = image_to_png_bytes(cipher)
    png_b64 = png_bytes_to_base64(png_bytes)

    payload = {
        "padded_shape": list(cipher.shape),
        "block_size": block_size,
        "metadata": meta,           # contains original_shape, perm_indices, seeds, etc.
        "cipher_png_b64": png_b64,
    }

    # 4) simulate network
    serialized, latency_ms, rtt_ms = simulate_network_send(payload)

    # 5) deserialize
    recv_payload = json.loads(serialized)
    recv_meta = recv_payload["metadata"]
    recv_b64 = recv_payload["cipher_png_b64"]

    recv_png_bytes = base64_to_png_bytes(recv_b64)
    recv_cipher = png_bytes_to_image(recv_png_bytes)

    # 6) decrypt and time it
    t1 = time.perf_counter()
    decrypted = decrypt_image(recv_cipher, recv_meta)
    dec_time_ms = (time.perf_counter() - t1) * 1000.0

    save_image(str(results_dir / "decrypted.png"), decrypted)

    # 7) validate exact equality
    validation_exact_match = bool(np.array_equal(original, decrypted))

    # 8) compute metrics (NPCR/UACI using differential test)
    # For NPCR/UACI, encrypt original & 1-pixel-modified version with same chaos seeds
    # so only plaintext changes.
    import secrets

    chaos_seed_perm = float(secrets.SystemRandom().uniform(0.1, 0.9))
    chaos_seed_diff = float(secrets.SystemRandom().uniform(0.1, 0.9))

    # original padded (again) with fixed seeds
    padded1, _ = ensure_block_compatible(original, block_size=block_size)
    cipher1, _ = encrypt_image(
        padded1,
        block_size=block_size,
        chaos_seed_perm=chaos_seed_perm,
        chaos_seed_diff=chaos_seed_diff,
    )

    # modify one pixel
    padded2 = padded1.copy()
    padded2[0, 0, 0] = (int(padded2[0, 0, 0]) + 50) % 256

    cipher2, _ = encrypt_image(
        padded2,
        block_size=block_size,
        chaos_seed_perm=chaos_seed_perm,
        chaos_seed_diff=chaos_seed_diff,
    )

    npcr = compute_npcr(cipher1, cipher2)
    uaci = compute_uaci(cipher1, cipher2)
    entropy = compute_entropy(cipher)  # entropy of cipher from main pipeline
    corr = compute_correlation(cipher)

    metrics_row = {
        "NPCR": npcr,
        "UACI": uaci,
        "Entropy": entropy,
        "corr_h": corr["corr_h"],
        "corr_v": corr["corr_v"],
        "corr_d": corr["corr_d"],
    }

    # save per-run metrics into CSV under integration/
    metrics_csv_path = results_dir / "metrics.csv"
    save_metrics(str(metrics_csv_path), metrics_row)

    summary = {
        "input_image": str(img_path),
        "block_size": block_size,
        "enc_time_ms": enc_time_ms,
        "dec_time_ms": dec_time_ms,
        "network_latency_ms": latency_ms,
        "network_rtt_ms": rtt_ms,
        "validation_exact_match": validation_exact_match,
        "NPCR": npcr,
        "UACI": uaci,
        "Entropy": entropy,
        "corr_h": corr["corr_h"],
        "corr_v": corr["corr_v"],
        "corr_d": corr["corr_d"],
    }

    # write summary.json
    with open(results_dir / "summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print("Integration summary:")
    for k, v in summary.items():
        print(f"  {k}: {v}")

    return summary


def main():
    parser = argparse.ArgumentParser(description="Full chaos image encryption integration test.")
    parser.add_argument(
        "--input",
        "-i",
        required=True,
        help="Path to input image (e.g., backend/datasets/lena.png or datasets/lena.png)",
    )
    parser.add_argument("--block_size", "-b", type=int, default=8)
    args = parser.parse_args()

    run_integration(args.input, block_size=args.block_size)


if __name__ == "__main__":
    main()
