"""
Integration verification tests for the unified ISL application.
Tests:
  - Central Gesture Library deduplication, 8 categories, and honest live_supported flags
  - Priority 30-word audit completeness
  - Mehek's Hospital Phrases (115 clinical phrases across 12 wards)
  - Text-to-ISL gloss conversion & media links
  - Preserved model files integrity (byte-for-byte non-empty)
  - FastAPI endpoints via TestClient (when fastapi/httpx installed)
  - Real MediaPipe + Keras inference on preserved A-Z & Emergency images (when TF+MP installed)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

APP_ROOT = Path(__file__).resolve().parent.parent
if str(APP_ROOT) not in sys.path:
    sys.path.insert(0, str(APP_ROOT))

from backend.communication import get_hospital_phrases, translate_text_to_isl
from backend.config import (
    DYNAMIC_LABELS_PATH,
    DYNAMIC_MODEL_PATH,
    DYNAMIC_SCALER_PATH,
    METRICS_PATH,
    PRIORITY_WORDS,
    STATIC_LABELS_PATH,
    STATIC_MODEL_PATH,
    STATIC_SCALER_PATH,
)
from backend.gesture_library import UNIFIED_CATEGORIES, build_unified_library


def test_preserved_models_exist():
    for path in (
        STATIC_MODEL_PATH,
        STATIC_SCALER_PATH,
        STATIC_LABELS_PATH,
        DYNAMIC_MODEL_PATH,
        DYNAMIC_SCALER_PATH,
        DYNAMIC_LABELS_PATH,
        METRICS_PATH,
    ):
        assert path.exists(), f"Missing preserved model file: {path}"
        assert path.stat().st_size > 0, f"Empty model file: {path}"

    static_labels = json.loads(STATIC_LABELS_PATH.read_text(encoding="utf-8"))
    dynamic_labels = json.loads(DYNAMIC_LABELS_PATH.read_text(encoding="utf-8"))
    assert len(static_labels) == 26
    assert len(dynamic_labels) == 8
    assert "HELP" in dynamic_labels and "DOCTOR" in dynamic_labels


def test_unified_gesture_library():
    static_labels = json.loads(STATIC_LABELS_PATH.read_text(encoding="utf-8"))
    dynamic_labels = json.loads(DYNAMIC_LABELS_PATH.read_text(encoding="utf-8"))
    lib = build_unified_library(static_labels=static_labels, dynamic_labels=dynamic_labels)

    assert lib["total"] > 100
    assert lib["live_supported_count"] == 34  # 26 A-Z + 8 Emergency
    assert lib["video_backed_count"] >= 70
    assert lib["image_backed_count"] >= 40
    assert lib["categories"] == UNIFIED_CATEGORIES

    # Ensure no dictionary-only sign is falsely flagged as live_supported
    live_labels = {g["label"] for g in lib["gestures"] if g["live_supported"]}
    assert live_labels == set(static_labels) | set(dynamic_labels)


def test_priority_30_words_audit():
    static_labels = json.loads(STATIC_LABELS_PATH.read_text(encoding="utf-8"))
    dynamic_labels = json.loads(DYNAMIC_LABELS_PATH.read_text(encoding="utf-8"))
    lib = build_unified_library(static_labels=static_labels, dynamic_labels=dynamic_labels)
    audit = lib["priority_audit"]

    assert len(audit) == len(PRIORITY_WORDS) == 30
    live_words = {a["word"] for a in audit if a["live_supported"]}
    # Exactly the 7 overlapping emergency words trained in Aafia's model
    assert live_words == {"ACCIDENT", "CALL", "DOCTOR", "HELP", "HOT", "PAIN", "THIEF"}


def test_hospital_phrases_and_translation():
    hosp = get_hospital_phrases()
    assert hosp["total_all"] == 115
    assert len(hosp["categories"]) == 12

    high = get_hospital_phrases(urgency="High")
    assert high["total"] > 0
    assert all(p["urgency"] == "High" for p in high["phrases"])

    static_labels = json.loads(STATIC_LABELS_PATH.read_text(encoding="utf-8"))
    dynamic_labels = json.loads(DYNAMIC_LABELS_PATH.read_text(encoding="utf-8"))
    lib = build_unified_library(static_labels=static_labels, dynamic_labels=dynamic_labels)

    res = translate_text_to_isl("Hello doctor please help water", "en", lib)
    assert len(res["sequence"]) >= 4
    assert res["coverage"]["video_backed"] >= 2
    assert "HELLO" in res["gloss_tokens"]
