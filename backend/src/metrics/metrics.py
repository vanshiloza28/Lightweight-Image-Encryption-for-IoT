import numpy as np
import pandas as pd
from math import log2
from typing import Dict, Tuple


# ---------------------- NPCR ---------------------- #
def compute_npcr(img1: np.ndarray, img2: np.ndarray) -> float:
    """
    NPCR = (Number of pixels that change / total pixels) * 100
    """
    diff = img1 != img2
    changed = np.sum(diff)
    total = img1.size
    return (changed / total) * 100


# ---------------------- UACI ---------------------- #
def compute_uaci(img1: np.ndarray, img2: np.ndarray) -> float:
    """
    UACI = (Average intensity difference / 255 ) * 100
    """
    diff = np.abs(img1.astype(np.int16) - img2.astype(np.int16))
    return (np.mean(diff) / 255) * 100


# ---------------------- Entropy ---------------------- #
def compute_entropy(img: np.ndarray) -> float:
    """
    Shannon entropy for images (per channel averaged).
    Values close to 8 indicate high randomness.
    """
    if img.ndim == 3:
        # For RGB: entropy per channel, then mean
        ent_channels = [compute_entropy(img[:, :, c]) for c in range(img.shape[2])]
        return np.mean(ent_channels)

    # Grayscale or single channel
    hist, _ = np.histogram(img.flatten(), bins=256, range=(0, 255), density=True)
    hist = hist[hist > 0]  # remove zeros
    entropy = -np.sum(hist * np.log2(hist))
    return entropy


# ---------------------- Correlation ---------------------- #
def _correlation_coefficient(pixels1, pixels2):
    if len(pixels1) != len(pixels2):
        return 0
    if len(pixels1) == 0:
        return 0
    return np.corrcoef(pixels1, pixels2)[0, 1]


def compute_correlation(img: np.ndarray) -> Dict[str, float]:
    """
    Compute correlation for adjacent pixels in 3 directions:
        Horizontal, Vertical, Diagonal
    """
    H, W = img.shape[0], img.shape[1]

    # Pick random pixel pairs
    sample = 3000  # enough for reliability
    xs = np.random.randint(0, H - 1, sample)
    ys = np.random.randint(0, W - 1, sample)

    if img.ndim == 3:
        # RGB: flatten channels
        img = img.mean(axis=2).astype(np.uint8)

    # Horizontal: (x,y) vs (x,y+1)
    h1 = img[xs, ys]
    h2 = img[xs, ys + 1]

    # Vertical: (x,y) vs (x+1,y)
    v1 = img[xs, ys]
    v2 = img[xs + 1, ys]

    # Diagonal: (x,y) vs (x+1,y+1)
    d1 = img[xs, ys]
    d2 = img[xs + 1, ys + 1]

    return {
        "corr_h": _correlation_coefficient(h1, h2),
        "corr_v": _correlation_coefficient(v1, v2),
        "corr_d": _correlation_coefficient(d1, d2),
    }


from pandas.errors import EmptyDataError

def save_metrics(path: str, metrics: Dict[str, float]):
    """
    Append metrics into CSV file.
    If file does not exist or is empty, create a new one.
    """
    df = pd.DataFrame([metrics])

    try:
        old = pd.read_csv(path)
        if old.empty:
            df.to_csv(path, index=False)
        else:
            df = pd.concat([old, df], ignore_index=True)
            df.to_csv(path, index=False)
    except (FileNotFoundError, EmptyDataError):
        # File doesn't exist OR is empty → create new file
        df.to_csv(path, index=False)
