"""Privacy stubs for face/hand blurring.

Implementations can be plugged in later; for now pass-through.
"""

import numpy as np


def blur_faces(frame_bgr: np.ndarray) -> np.ndarray:
    return frame_bgr


def blur_hands(frame_bgr: np.ndarray) -> np.ndarray:
    return frame_bgr


