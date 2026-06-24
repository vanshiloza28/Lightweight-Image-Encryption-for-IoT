import numpy as np

# Nibble S-box + inverse
SBOX = np.array([0xC,5,6,0xB,9,0,0xA,0xD,3,0xE,0xF,8,4,7,1,2], dtype=np.uint8)
INV_SBOX = np.argsort(SBOX)

def present_encrypt(img: np.ndarray, key: int = 0xA3):
    x = img ^ key
    # nibble substitution
    hi = (x >> 4) & 0xF
    lo = x & 0xF
    x = (SBOX[hi] << 4) | SBOX[lo]
    # rotation
    idx = np.indices(x.shape).sum(axis=0) % 8
    return np.uint8(((x << idx) | (x >> (8 - idx))) & 0xFF)

def present_decrypt(cipher: np.ndarray, key: int = 0xA3):
    x = cipher.copy()
    idx = np.indices(x.shape).sum(axis=0) % 8
    x = np.uint8(((x >> idx) | (x << (8 - idx))) & 0xFF)
    hi = (x >> 4) & 0xF
    lo = x & 0xF
    x = (INV_SBOX[hi] << 4) | INV_SBOX[lo]
    return (x ^ key).astype(np.uint8)
