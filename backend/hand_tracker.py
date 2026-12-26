"""
MediaPipe Hands landmark extraction & scale/translation-invariant normalization.

Supports BOTH 1-hand and 2-hand gestures (essential for Indian Sign Language,
where most A-Z alphabet signs and many emergency words use two hands).

Output feature vector dimension: 128 floats
  - [0:63]    : Hand 1 normalized (x, y, z) x 21 landmarks
  - [63:126]  : Hand 2 normalized (x, y, z) x 21 landmarks (zeros if 1 hand)
  - [126:128] : Presence flags [has_hand_1, has_hand_2]

Hands are canonically ordered from left to right by wrist x-coordinate so that
hand slot assignment is deterministic and invariant to MediaPipe detection order.
"""

from __future__ import annotations

import threading
from typing import Optional

import cv2
import numpy as np

from backend.config import COORDS_PER_LANDMARK, HAND_FEATURE_DIM, NUM_HANDS, NUM_LANDMARKS

try:
    import mediapipe as mp

    MP_AVAILABLE = True
    MP_ERROR: Optional[str] = None
except Exception as exc:
    mp = None
    MP_AVAILABLE = False
    MP_ERROR = str(exc)


def normalize_hand_landmarks(hands_pts: list[np.ndarray]) -> np.ndarray:
    """
    Convert 1 or 2 arrays of shape (21, 3) into a canonical 128-dim normalized vector.

    - If 2 hands are detected:
        Center at the midpoint of the two wrists and scale by the maximum
        2D/3D Euclidean distance from the midpoint across all 42 landmarks.
        This preserves the exact relative geometry and touch points between
        both hands (critical for ISL letters like A, B, D, E, F, M, N, T, X).
    - If 1 hand is detected:
        Center at that hand's wrist and scale by max distance from wrist
        across its 21 landmarks (Slot 2 remains zeros).
    """
    out = np.zeros(HAND_FEATURE_DIM, dtype=np.float32)
    if not hands_pts:
        return out

    # Sort canonically left-to-right by wrist x coordinate
    hands_sorted = sorted(hands_pts[:NUM_HANDS], key=lambda h: float(h[0, 0]))

    if len(hands_sorted) == 1:
        h0 = hands_sorted[0].astype(np.float32)
        origin = h0[0].copy()  # wrist
        rel = h0 - origin
        scale = float(np.max(np.linalg.norm(rel[:, :2], axis=1)))
        if scale < 1e-6:
            scale = 1.0
        out[0:63] = (rel / scale).reshape(-1)
        out[126] = 1.0
        out[127] = 0.0
    else:
        h0 = hands_sorted[0].astype(np.float32)
        h1 = hands_sorted[1].astype(np.float32)
        combined = np.concatenate([h0, h1], axis=0)  # (42, 3)
        origin = (h0[0] + h1[0]) * 0.5  # midpoint of wrists
        rel = combined - origin
        scale = float(np.max(np.linalg.norm(rel[:, :2], axis=1)))
        if scale < 1e-6:
            scale = 1.0
        rel_norm = rel / scale
        out[0:63] = rel_norm[:21].reshape(-1)
        out[63:126] = rel_norm[21:42].reshape(-1)
        out[126] = 1.0
        out[127] = 1.0

    return out


def flip_landmarks_horizontal(features: np.ndarray) -> np.ndarray:
    """
    Mirror a 128-dim feature vector horizontally (x -> -x) and re-sort hands.
    Used for data augmentation so webcam mirroring does not hurt accuracy.
    """
    out = np.zeros(HAND_FEATURE_DIM, dtype=np.float32)
    has_h1 = features[126] > 0.5
    has_h2 = features[127] > 0.5

    if has_h1 and not has_h2:
        h0 = features[0:63].reshape(NUM_LANDMARKS, COORDS_PER_LANDMARK).copy()
        h0[:, 0] *= -1.0
        out[0:63] = h0.reshape(-1)
        out[126] = 1.0
        out[127] = 0.0
    elif has_h1 and has_h2:
        h0 = features[0:63].reshape(NUM_LANDMARKS, COORDS_PER_LANDMARK).copy()
        h1 = features[63:126].reshape(NUM_LANDMARKS, COORDS_PER_LANDMARK).copy()
        h0[:, 0] *= -1.0
        h1[:, 0] *= -1.0
        # Re-sort left-to-right by mirrored wrist x
        hands = sorted([h0, h1], key=lambda h: float(h[0, 0]))
        out[0:63] = hands[0].reshape(-1)
        out[63:126] = hands[1].reshape(-1)
        out[126] = 1.0
        out[127] = 1.0
    return out


def extract_raw_hands_from_results(results) -> tuple[list[np.ndarray], list[list[dict]]]:
    """Return raw (21,3) numpy arrays and JSON-serializable 2D landmark dicts."""
    if not results or not results.multi_hand_landmarks:
        return [], []
    raw_arrays: list[np.ndarray] = []
    json_hands: list[list[dict]] = []
    for hand_lms in results.multi_hand_landmarks[:NUM_HANDS]:
        arr = np.array(
            [[lm.x, lm.y, lm.z] for lm in hand_lms.landmark],
            dtype=np.float32,
        )
        raw_arrays.append(arr)
        json_hands.append(
            [{"x": round(float(lm.x), 4), "y": round(float(lm.y), 4), "z": round(float(lm.z), 4)} for lm in hand_lms.landmark]
        )
    return raw_arrays, json_hands


class HandTracker:
    """Thread-safe wrapper around MediaPipe Hands."""

    def __init__(
        self,
        static_image_mode: bool = False,
        max_num_hands: int = NUM_HANDS,
        min_detection_confidence: float = 0.5,
        min_tracking_confidence: float = 0.5,
        model_complexity: int = 1,
    ) -> None:
        self._lock = threading.Lock()
        self.available = MP_AVAILABLE
        self.error = MP_ERROR
        self._hands = None
        if MP_AVAILABLE:
            self._hands = mp.solutions.hands.Hands(
                static_image_mode=static_image_mode,
                max_num_hands=max_num_hands,
                min_detection_confidence=min_detection_confidence,
                min_tracking_confidence=min_tracking_confidence,
                model_complexity=model_complexity,
            )

    def extract(self, bgr_image: np.ndarray) -> tuple[Optional[np.ndarray], list[list[dict]], int]:
        """
        Process a BGR OpenCV image.
        Returns:
          - 128-dim normalized feature vector (or None if no hand detected)
          - JSON-serializable landmark list for frontend overlay rendering
          - number of detected hands (0, 1, or 2)
        """
        if not self._hands or bgr_image is None or bgr_image.size == 0:
            return None, [], 0

        rgb = cv2.cvtColor(bgr_image, cv2.COLOR_BGR2RGB)
        with self._lock:
            results = self._hands.process(rgb)

        raw_arrays, json_hands = extract_raw_hands_from_results(results)
        if not raw_arrays:
            return None, [], 0

        features = normalize_hand_landmarks(raw_arrays)
        return features, json_hands, len(raw_arrays)

    def close(self) -> None:
        with self._lock:
            if self._hands is not None:
                try:
                    self._hands.close()
                except Exception:
                    pass
                self._hands = None
