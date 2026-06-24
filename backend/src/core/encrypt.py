import numpy as np
from typing import Tuple, Dict, Any
import secrets

from .chaos_maps import get_keystream
from .utils import ensure_block_compatible, crop_to_shape


def _bit_rotate_left(arr: np.ndarray, shift: int = 1) -> np.ndarray:
    """
    Circular left bit rotation on uint8 array.
    """
    return ((arr << shift) | (arr >> (8 - shift))) & 0xFF


def _bit_rotate_right(arr: np.ndarray, shift: int = 1) -> np.ndarray:
    """
    Circular right bit rotation on uint8 array.
    """
    return ((arr >> shift) | (arr << (8 - shift))) & 0xFF


def _image_to_blocks(img: np.ndarray, block_size: int) -> np.ndarray:
    """
    Convert (H,W,C) image into blocks of shape:
    (num_blocks, block_size, block_size, C)
    """
    h, w, c = img.shape
    assert h % block_size == 0 and w % block_size == 0

    blocks_h = h // block_size
    blocks_w = w // block_size
    blocks = []

    for i in range(blocks_h):
        for j in range(blocks_w):
            block = img[
                i * block_size : (i + 1) * block_size,
                j * block_size : (j + 1) * block_size,
                :
            ]
            blocks.append(block)

    return np.stack(blocks, axis=0)  # (N, B, B, C)


def _blocks_to_image(blocks: np.ndarray,
                     img_shape: Tuple[int, int, int],
                     block_size: int) -> np.ndarray:
    """
    Reconstruct image (H,W,C) from blocks (N,B,B,C).
    """
    h, w, c = img_shape
    blocks_h = h // block_size
    blocks_w = w // block_size

    img = np.zeros((h, w, c), dtype=blocks.dtype)

    idx = 0
    for i in range(blocks_h):
        for j in range(blocks_w):
            img[
                i * block_size : (i + 1) * block_size,
                j * block_size : (j + 1) * block_size,
                :
            ] = blocks[idx]
            idx += 1

    return img


def _generate_permutation(num_blocks: int, seed: float) -> np.ndarray:
    """
    Use chaotic sequence to derive a permutation of block indices.

    Steps:
        - create chaotic keystream of length num_blocks
        - sort by value to get permutation order
    """
    chaos_seq = get_keystream(num_blocks, seed=seed, map_type="logistic")
    # argsort gives indices that would sort the array
    perm = np.argsort(chaos_seq)
    return perm.astype(np.int32)


def encrypt_image(img: np.ndarray,
                  block_size: int = 8,
                  chaos_seed_perm: float = None,
                  chaos_seed_diff: float = None) -> Tuple[np.ndarray, Dict[str, Any]]:
    """
    Full encryption pipeline for an RGB image.

    Steps:
        1. Pad to block compatibility
        2. Block permutation using chaos
        3. Diffusion: XOR + circular left shift

    Returns:
        cipher_img, metadata dict
        metadata includes:
            - original_shape
            - padded_shape
            - block_size
            - perm_indices (list of int)
            - chaos_seed_perm
            - chaos_seed_diff
    """
    # 1. Pad
    padded, original_shape = ensure_block_compatible(img, block_size=block_size)
    h, w, c = padded.shape

    # Generate seeds if not provided
    if chaos_seed_perm is None:
        chaos_seed_perm = float(secrets.SystemRandom().uniform(0.1, 0.9))
    if chaos_seed_diff is None:
        chaos_seed_diff = float(secrets.SystemRandom().uniform(0.1, 0.9))

    # 2. Block permutation
    blocks = _image_to_blocks(padded, block_size=block_size)
    num_blocks = blocks.shape[0]

    perm_indices = _generate_permutation(num_blocks, seed=chaos_seed_perm)
    # permuted_blocks[i] = blocks[perm_indices[i]]
    permuted_blocks = blocks[perm_indices]

    permuted_img = _blocks_to_image(permuted_blocks, padded.shape, block_size)

    # 3. Diffusion: XOR + bit rotation
    flat = permuted_img.reshape(-1).astype(np.uint8)
    ks = get_keystream(len(flat), seed=chaos_seed_diff, map_type="tent")
    mixed = flat ^ ks
    rotated = _bit_rotate_left(mixed, shift=1)

    cipher_img = rotated.reshape(padded.shape)

    metadata = {
        "original_shape": original_shape,
        "padded_shape": padded.shape,
        "block_size": block_size,
        "perm_indices": perm_indices.tolist(),
        "chaos_seed_perm": chaos_seed_perm,
        "chaos_seed_diff": chaos_seed_diff,
    }

    return cipher_img, metadata
