import numpy as np
from typing import Dict, Any

from .chaos_maps import get_keystream
from .utils import crop_to_shape
from .encrypt import (
    _bit_rotate_left,
    _bit_rotate_right,
    _image_to_blocks,
    _blocks_to_image,
)


def decrypt_image(cipher_img: np.ndarray,
                  metadata: Dict[str, Any]) -> np.ndarray:
    """
    Reverse of encrypt_image.

    Steps:
        1. Reverse diffusion: right rotate bits, XOR with keystream
        2. Reverse block permutation using inverse indices
        3. Crop back to original shape
    """
    original_shape = tuple(metadata["original_shape"])
    padded_shape = tuple(metadata["padded_shape"])
    block_size = int(metadata["block_size"])
    perm_indices = np.array(metadata["perm_indices"], dtype=np.int32)
    chaos_seed_perm = float(metadata["chaos_seed_perm"])
    chaos_seed_diff = float(metadata["chaos_seed_diff"])

    # Ensure cipher shape matches padded shape
    if cipher_img.shape != padded_shape:
        raise ValueError(
            f"Cipher image shape {cipher_img.shape} does not match padded shape {padded_shape}"
        )

    # 1. Reverse diffusion
    flat = cipher_img.reshape(-1).astype(np.uint8)
    # reverse rotation first
    rotated_back = _bit_rotate_right(flat, shift=1)
    # then XOR with same keystream
    ks = get_keystream(len(flat), seed=chaos_seed_diff, map_type="tent")
    restored_flat = rotated_back ^ ks
    restored_img = restored_flat.reshape(padded_shape)

    # 2. Reverse block permutation
    blocks = _image_to_blocks(restored_img, block_size=block_size)
    num_blocks = blocks.shape[0]

    if len(perm_indices) != num_blocks:
        raise ValueError("Permutation indices length does not match number of blocks.")

    # Inverse permutation: inv_perm[perm_indices[i]] = i
    inv_perm = np.zeros_like(perm_indices)
    inv_perm[perm_indices] = np.arange(num_blocks, dtype=np.int32)

    # original_blocks[i] = blocks[inv_perm[i]]
    original_blocks = blocks[inv_perm]
    reconstructed = _blocks_to_image(original_blocks, padded_shape, block_size)

    # 3. Crop to original shape
    dec = crop_to_shape(reconstructed, original_shape)
    return dec
