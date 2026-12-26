"""
Real-time ISL Model Inference & Multi-Frame Stability Smoother.

Preserves Aafia's exact trained model loading, scaling, velocity calculation,
and smoothing pipeline (zero mock predictions or random fallbacks).
"""

from __future__ import annotations

import json
import threading
from collections import deque
from typing import Optional

import joblib
import numpy as np

from backend.config import (
    DEFAULT_CONFIDENCE_THRESHOLD,
    DEFAULT_DYNAMIC_CONFIDENCE_THRESHOLD,
    DEFAULT_SMOOTHING_WINDOW,
    DEFAULT_STABILITY_REQUIRED,
    DYNAMIC_LABELS_PATH,
    DYNAMIC_MODEL_PATH,
    DYNAMIC_SCALER_PATH,
    DYNAMIC_SKLEARN_FALLBACK_PATH,
    LOW_CONFIDENCE_MESSAGE,
    METRICS_PATH,
    SEQUENCE_LENGTH,
    STATIC_LABELS_PATH,
    STATIC_MODEL_PATH,
    STATIC_SCALER_PATH,
    STATIC_SKLEARN_FALLBACK_PATH,
)
from backend.metadata import get_gesture_metadata


class ISLPredictor:
    """Thread-safe predictor supporting both static A-Z and dynamic emergency gestures."""

    def __init__(self) -> None:
        self._lock = threading.Lock()

        self.static_model = None
        self.static_backend: Optional[str] = None
        self.static_scaler = None
        self.static_labels: list[str] = []

        self.dynamic_model = None
        self.dynamic_backend: Optional[str] = None
        self.dynamic_scaler = None
        self.dynamic_labels: list[str] = []

        self.metrics: dict = {}

        # Per-session smoothing buffers
        self._static_prob_window: deque[np.ndarray] = deque(maxlen=DEFAULT_SMOOTHING_WINDOW)
        self._static_label_window: deque[str] = deque(maxlen=DEFAULT_SMOOTHING_WINDOW)
        self._dynamic_frame_buffer: deque[np.ndarray] = deque(maxlen=SEQUENCE_LENGTH)
        self._dynamic_prob_window: deque[np.ndarray] = deque(maxlen=4)

        self.load_models()

    def load_models(self) -> None:
        """Load trained static & dynamic models from disk (never retrains)."""
        if METRICS_PATH.exists():
            try:
                self.metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
            except Exception:
                self.metrics = {}

        # Static alphabet model (A-Z)
        if STATIC_SCALER_PATH.exists() and STATIC_LABELS_PATH.exists():
            self.static_scaler = joblib.load(STATIC_SCALER_PATH)
            self.static_labels = json.loads(STATIC_LABELS_PATH.read_text(encoding="utf-8"))
            if STATIC_MODEL_PATH.exists():
                import tensorflow as tf

                self.static_model = tf.keras.models.load_model(STATIC_MODEL_PATH)
                self.static_backend = "keras"
            elif STATIC_SKLEARN_FALLBACK_PATH.exists():
                self.static_model = joblib.load(STATIC_SKLEARN_FALLBACK_PATH)
                self.static_backend = "sklearn"

        # Dynamic emergency words model (8 classes)
        if DYNAMIC_SCALER_PATH.exists() and DYNAMIC_LABELS_PATH.exists():
            self.dynamic_scaler = joblib.load(DYNAMIC_SCALER_PATH)
            self.dynamic_labels = json.loads(DYNAMIC_LABELS_PATH.read_text(encoding="utf-8"))
            if DYNAMIC_MODEL_PATH.exists():
                import tensorflow as tf

                self.dynamic_model = tf.keras.models.load_model(DYNAMIC_MODEL_PATH)
                self.dynamic_backend = "keras"
            elif DYNAMIC_SKLEARN_FALLBACK_PATH.exists():
                self.dynamic_model = joblib.load(DYNAMIC_SKLEARN_FALLBACK_PATH)
                self.dynamic_backend = "sklearn"

    @property
    def static_ready(self) -> bool:
        return self.static_model is not None and self.static_scaler is not None and len(self.static_labels) > 0

    @property
    def dynamic_ready(self) -> bool:
        return self.dynamic_model is not None and self.dynamic_scaler is not None and len(self.dynamic_labels) > 0

    def reset_buffers(self) -> None:
        with self._lock:
            self._static_prob_window.clear()
            self._static_label_window.clear()
            self._dynamic_frame_buffer.clear()
            self._dynamic_prob_window.clear()

    def predict_static(
        self,
        features: np.ndarray,
        confidence_threshold: float = DEFAULT_CONFIDENCE_THRESHOLD,
        smoothing_window: int = DEFAULT_SMOOTHING_WINDOW,
        stability_required: int = DEFAULT_STABILITY_REQUIRED,
    ) -> dict:
        if not self.static_ready:
            return {
                "status": "model_not_loaded",
                "mode": "alphabet",
                "recognized": False,
                "label": "MODEL NOT LOADED",
                "display_text": "MODEL NOT LOADED",
                "confidence": 0.0,
                "top_predictions": [],
            }

        x = self.static_scaler.transform(features.reshape(1, -1))
        if self.static_backend == "keras":
            probs = np.asarray(self.static_model(x, training=False).numpy()[0], dtype=np.float32)
        else:
            probs = np.asarray(self.static_model.predict_proba(x)[0], dtype=np.float32)

        with self._lock:
            if self._static_prob_window.maxlen != smoothing_window:
                old = list(self._static_prob_window)[-smoothing_window:]
                self._static_prob_window = deque(old, maxlen=smoothing_window)
                old_l = list(self._static_label_window)[-smoothing_window:]
                self._static_label_window = deque(old_l, maxlen=smoothing_window)

            self._static_prob_window.append(probs)
            avg_probs = np.mean(np.stack(list(self._static_prob_window), axis=0), axis=0)
            best_idx = int(np.argmax(avg_probs))
            best_label = self.static_labels[best_idx]
            best_conf = float(avg_probs[best_idx])

            raw_idx = int(np.argmax(probs))
            self._static_label_window.append(self.static_labels[raw_idx])
            recent_hits = sum(1 for lbl in self._static_label_window if lbl == best_label)
            buffer_len = len(self._static_prob_window)

        top_indices = np.argsort(avg_probs)[::-1][:3]
        top_preds = [
            {
                "label": self.static_labels[int(i)],
                "confidence": round(float(avg_probs[int(i)]), 4),
            }
            for i in top_indices
        ]

        min_hits = min(stability_required, max(1, buffer_len))
        is_confident = best_conf >= confidence_threshold and recent_hits >= min_hits

        if is_confident:
            meta = get_gesture_metadata(best_label)
            return {
                "status": "recognized",
                "mode": "alphabet",
                "recognized": True,
                "label": best_label,
                "display_text": best_label,
                "confidence": round(best_conf, 4),
                "stability_hits": recent_hits,
                "buffer_size": buffer_len,
                "metadata": meta,
                "top_predictions": top_preds,
            }

        return {
            "status": "low_confidence",
            "mode": "alphabet",
            "recognized": False,
            "label": "UNKNOWN",
            "display_text": LOW_CONFIDENCE_MESSAGE,
            "confidence": round(best_conf, 4),
            "raw_candidate": best_label,
            "stability_hits": recent_hits,
            "buffer_size": buffer_len,
            "top_predictions": top_preds,
        }

    def predict_dynamic(
        self,
        features: np.ndarray,
        confidence_threshold: float = DEFAULT_DYNAMIC_CONFIDENCE_THRESHOLD,
    ) -> dict:
        if not self.dynamic_ready:
            return {
                "status": "model_not_loaded",
                "mode": "emergency",
                "recognized": False,
                "label": "DYNAMIC MODEL UNAVAILABLE",
                "display_text": "DYNAMIC MODEL NOT LOADED",
                "confidence": 0.0,
                "sequence_progress": 0.0,
                "top_predictions": [],
            }

        with self._lock:
            self._dynamic_frame_buffer.append(features.astype(np.float32))
            buf_len = len(self._dynamic_frame_buffer)
            if buf_len < SEQUENCE_LENGTH:
                return {
                    "status": "collecting",
                    "mode": "emergency",
                    "recognized": False,
                    "label": "COLLECTING FRAMES",
                    "display_text": f"PERFORM SIGN ({buf_len}/{SEQUENCE_LENGTH})",
                    "confidence": 0.0,
                    "sequence_progress": round(buf_len / SEQUENCE_LENGTH, 3),
                    "buffer_size": buf_len,
                    "top_predictions": [],
                }
            seq = np.stack(list(self._dynamic_frame_buffer), axis=0)  # (T, 128)

        # Compute velocity deltas EXACTLY matching Aafia's training pipeline
        vel = np.zeros_like(seq, dtype=np.float32)
        vel[1:, :] = seq[1:, :] - seq[:-1, :]
        vel[:, 126:] = 0.0
        seq_v = np.concatenate([seq, vel], axis=-1)  # (T, 256)

        T, F = seq_v.shape
        seq_s = self.dynamic_scaler.transform(seq_v.reshape(-1, F)).reshape(1, T, F)

        if self.dynamic_backend == "keras":
            probs = np.asarray(self.dynamic_model(seq_s, training=False).numpy()[0], dtype=np.float32)
        else:
            pooled = np.concatenate([seq_s.mean(axis=1), seq_s.std(axis=1)], axis=1)
            probs = np.asarray(self.dynamic_model.predict_proba(pooled)[0], dtype=np.float32)

        with self._lock:
            self._dynamic_prob_window.append(probs)
            avg_probs = np.mean(np.stack(list(self._dynamic_prob_window), axis=0), axis=0)

        best_idx = int(np.argmax(avg_probs))
        best_label = self.dynamic_labels[best_idx]
        best_conf = float(avg_probs[best_idx])

        top_indices = np.argsort(avg_probs)[::-1][:3]
        top_preds = [
            {
                "label": self.dynamic_labels[int(i)],
                "confidence": round(float(avg_probs[int(i)]), 4),
            }
            for i in top_indices
        ]

        if best_conf >= confidence_threshold:
            meta = get_gesture_metadata(best_label)
            return {
                "status": "recognized",
                "mode": "emergency",
                "recognized": True,
                "label": best_label,
                "display_text": meta["display_name"].upper(),
                "confidence": round(best_conf, 4),
                "sequence_progress": 1.0,
                "buffer_size": SEQUENCE_LENGTH,
                "metadata": meta,
                "top_predictions": top_preds,
            }

        return {
            "status": "low_confidence",
            "mode": "emergency",
            "recognized": False,
            "label": "UNKNOWN",
            "display_text": LOW_CONFIDENCE_MESSAGE,
            "confidence": round(best_conf, 4),
            "raw_candidate": best_label,
            "sequence_progress": 1.0,
            "buffer_size": SEQUENCE_LENGTH,
            "top_predictions": top_preds,
        }
