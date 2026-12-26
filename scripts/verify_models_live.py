"""
Verify preserved Aafia trained models on the actual reference library images
and save honest verification metrics to models/live_verification_results.json.

NOTE: Reference library images are a tiny sanity check (1 image per class), NOT
an independent held-out benchmark. The primary held-out evaluation remains
models/model_metrics.json (2,407 static test images, 62 dynamic test videos).
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import cv2

APP_ROOT = Path(__file__).resolve().parent.parent
if str(APP_ROOT) not in sys.path:
    sys.path.insert(0, str(APP_ROOT))

from backend.config import ALPHABET_DIR, EVAL_RESULTS_PATH
from backend.hand_tracker import HandTracker
from backend.predictor import ISLPredictor


def main() -> int:
    print("Initializing MediaPipe HandTracker (static_image_mode=True)...")
    tracker = HandTracker(static_image_mode=True, max_num_hands=2, min_detection_confidence=0.35)
    print(f"MediaPipe available: {tracker.available}")
    if not tracker.available:
        print(f"MediaPipe error: {tracker.error}")
        return 1

    print("Loading preserved Keras models & scalers...")
    predictor = ISLPredictor()
    print(f"Static model ready: {predictor.static_ready} ({predictor.static_backend}, {len(predictor.static_labels)} classes)")
    print(f"Dynamic model ready: {predictor.dynamic_ready} ({predictor.dynamic_backend}, {len(predictor.dynamic_labels)} classes)")

    if not predictor.static_ready:
        print("Static model did not load!")
        return 1

    results = []
    correct = 0
    detected = 0
    total = 0

    for img_path in sorted(ALPHABET_DIR.glob("*.jpg")):
        expected = img_path.stem.upper()
        total += 1
        img = cv2.imread(str(img_path))
        if img is None:
            results.append({"expected": expected, "detected": False, "predicted": None, "confidence": 0.0, "correct": False})
            continue
        features, _, hand_count = tracker.extract(img)
        if features is None or hand_count == 0:
            results.append({"expected": expected, "detected": False, "predicted": None, "confidence": 0.0, "correct": False})
            continue

        detected += 1
        predictor.reset_buffers()
        out = predictor.predict_static(features, confidence_threshold=0.1, smoothing_window=1, stability_required=1)
        pred = out.get("label") if out.get("recognized") else out.get("raw_candidate")
        conf = float(out.get("confidence", 0.0))
        ok = pred == expected
        if ok:
            correct += 1
        results.append({
            "expected": expected,
            "detected": True,
            "hand_count": hand_count,
            "predicted": pred,
            "confidence": round(conf, 4),
            "correct": ok,
        })
        print(f"  {expected}: pred={pred} conf={conf*100:.1f}% hands={hand_count} {'OK' if ok else 'MISS'}")

    tracker.close()

    summary = {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "note": "Sanity check on the 26 RealSign reference images (1 per letter A-Z). Not a replacement for held-out test metrics in model_metrics.json.",
        "total_images": total,
        "hands_detected": detected,
        "correct_on_detected": correct,
        "accuracy_on_detected": round(correct / detected, 4) if detected else 0.0,
        "accuracy_overall": round(correct / total, 4) if total else 0.0,
        "static_model_loaded": predictor.static_ready,
        "dynamic_model_loaded": predictor.dynamic_ready,
        "per_image": results,
    }
    EVAL_RESULTS_PATH.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"\nSanity Check Complete: {correct}/{detected} detected correct ({summary['accuracy_on_detected']*100:.1f}%) | {correct}/{total} overall.")
    print(f"Saved to {EVAL_RESULTS_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
