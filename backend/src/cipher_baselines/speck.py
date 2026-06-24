import numpy as np

def rotate_left(x, r):
    return ((x << r) & 0xFF) | (x >> (8 - r))

def rotate_right(x, r):
    return (x >> r) | ((x << (8 - r)) & 0xFF)

def speck_encrypt(img: np.ndarray, key: int = 55):
    x = img.astype(np.uint8)
    x = (x + key) % 256
    x = rotate_left(x, 3)
    x = x ^ key
    return x

def speck_decrypt(cipher: np.ndarray, key: int = 55):
    x = cipher ^ key
    x = rotate_right(x, 3)
    x = (x - key) % 256
    return x.astype(np.uint8)
