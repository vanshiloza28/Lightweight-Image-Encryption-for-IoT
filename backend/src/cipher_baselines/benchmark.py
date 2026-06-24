import time
import tracemalloc
import numpy as np
import pandas as pd

from src.core.utils import load_image, ensure_block_compatible
from src.core.encrypt import encrypt_image
from src.core.decrypt import decrypt_image

from src.cipher_baselines.tiny_aes import tiny_aes_encrypt, tiny_aes_decrypt
from src.cipher_baselines.speck import speck_encrypt, speck_decrypt
from src.cipher_baselines.present import present_encrypt, present_decrypt

from src.metrics.metrics import (
    compute_npcr, compute_uaci, compute_entropy, compute_correlation
)

SAVE_PATH = "results/benchmarks.csv"


def profile(func, *args):
    tracemalloc.start()
    t0 = time.perf_counter()
    out = func(*args)
    elapsed = (time.perf_counter() - t0) * 1000  # ms
    mem = tracemalloc.get_traced_memory()[1] / 1024  # KB
    tracemalloc.stop()
    return out, elapsed, mem


def run_single(name, enc_func, dec_func, img):
    padded, _ = ensure_block_compatible(img, block_size=8)

    # ---- CHAOS SPECIAL CASE ---- #
    if name == "CHAOS":
        (cipher, meta), t_enc, mem_enc = profile(enc_func, padded)
        dec, t_dec, mem_dec = profile(dec_func, cipher, meta)

        # new encryption for NPCR
        (cipher2, meta2), _, _ = profile(enc_func, padded)

    else:
        # ---- Other Ciphers (TinyAES, SPECK, PRESENT) ---- #
        cipher, t_enc, mem_enc = profile(enc_func, padded)
        dec, t_dec, mem_dec = profile(dec_func, cipher)

        cipher2, _, _ = profile(enc_func, padded)

    # -------- METRIC COMPUTATION -------- #
    metrics = {
        "cipher": name,
        "enc_time_ms": t_enc,
        "dec_time_ms": t_dec,
        "enc_peak_kb": mem_enc,
        "dec_peak_kb": mem_dec,
        "npcr": compute_npcr(cipher, cipher2),
        "uaci": compute_uaci(cipher, cipher2),
        "entropy": compute_entropy(cipher),
        **compute_correlation(cipher)
    }
    return metrics



def main():
    img = load_image("datasets\pepper.png")

    results = []
    results.append(run_single("CHAOS", encrypt_image, decrypt_image, img))
    results.append(run_single("TinyAES", tiny_aes_encrypt, tiny_aes_decrypt, img))
    results.append(run_single("SPECK", speck_encrypt, speck_decrypt, img))
    results.append(run_single("PRESENT", present_encrypt, present_decrypt, img))

    df = pd.DataFrame(results)
    print("---- BENCHMARK RESULTS ----")
    print(df)
    print("Saving to:", SAVE_PATH)

    df.to_csv(SAVE_PATH, index=False)
    print("✔ File Saved Successfully!")


if __name__ == "__main__":
    main()
