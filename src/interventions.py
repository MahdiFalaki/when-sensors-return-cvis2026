"""One frozen zero-valued sensor intervention, before modality conversion."""

import hashlib
import numpy as np


def sensor_hash(array: np.ndarray) -> str:
    digest = hashlib.sha256()
    digest.update(str((array.shape, array.dtype.str)).encode())
    digest.update(array.tobytes())
    return digest.hexdigest()


def apply_blackout(visible, thermal, condition, frame_index, start, restoration):
    if condition not in {"CLEAN", "THERMAL_BLACKOUT", "RGB_BLACKOUT"}:
        raise ValueError(condition)
    if frame_index == 0 or not start <= frame_index < restoration or condition == "CLEAN":
        return visible, thermal
    if condition == "THERMAL_BLACKOUT":
        return visible, np.zeros_like(thermal)
    return np.zeros_like(visible), thermal
