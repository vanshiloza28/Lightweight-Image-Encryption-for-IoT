import numpy as np

def tiny_aes_encrypt(img: np.ndarray, key: int = 123):
    ks = np.full_like(img, key, dtype=np.uint8)
    return img ^ ks

def tiny_aes_decrypt(cipher: np.ndarray, key: int = 123):
    ks = np.full_like(cipher, key, dtype=np.uint8)
    return cipher ^ ks   # XOR undo is XOR again
