import numpy as np

# ------------------------ Chaos Maps ------------------------ #

def logistic_map(seed: float, r: float, size: int) -> np.ndarray:
    """
    Generate a logistic map sequence.

    x_{n+1} = r * x_n * (1 - x_n)
    """
    x = seed
    seq = np.zeros(size, dtype=np.float64)
    for i in range(size):
        x = r * x * (1 - x)
        seq[i] = x
    return seq


def tent_map(seed: float, mu: float, size: int) -> np.ndarray:
    """
    Generate a tent map sequence.

    x_{n+1} = x_n / mu           if x_n < mu
            = (1 - x_n)/(1-mu)   otherwise
    """
    x = seed
    seq = np.zeros(size, dtype=np.float64)
    for i in range(size):
        if x < mu:
            x = x / mu
        else:
            x = (1.0 - x) / (1.0 - mu)
        seq[i] = x
    return seq


def get_keystream(length: int,
                  seed: float,
                  map_type: str = "logistic") -> np.ndarray:
    """
    Generate a chaotic keystream in [0,255] as uint8.

    length  : number of elements needed
    seed    : initial seed (0 < seed < 1)
    map_type: "logistic" or "tent"
    """
    if not (0.0 < seed < 1.0):
        raise ValueError("Seed must be in (0,1) for chaos maps.")

    if map_type == "logistic":
        seq = logistic_map(seed, r=3.99, size=length)
    elif map_type == "tent":
        seq = tent_map(seed, mu=0.65, size=length)
    else:
        raise ValueError("Unknown chaos map type. Use 'logistic' or 'tent'.")

    # Normalize to [0,255]
    seq_min, seq_max = np.min(seq), np.max(seq)
    # Avoid division by zero if constant (should not happen for chaotic params)
    if seq_max - seq_min == 0:
        norm = np.zeros_like(seq, dtype=np.uint8)
    else:
        norm = (seq - seq_min) / (seq_max - seq_min)
        norm = np.floor(norm * 255).astype(np.uint8)

    return norm
