"""
Unified FastAPI Backend for the Complete Indian Sign Language (ISL) System.

Integrates all three team contributions into ONE application:
  - Aafia: Real-time 2-hand MediaPipe + TensorFlow/Keras recognition (A-Z + 8 Emergency dynamic words)
  - Ananya: Verified ISL Dictionary (ISLRTC alphabets/numbers, 75+ sign MP4 videos), Learning Centre metadata,
            and Text-to-ISL gloss engine
  - Mehek: Hospital Communication Mode (115 clinical phrases, 12 wards, EN/HI/KN), Speech-to-Sign vocab,
           and multilingual gTTS MP3 audio fallback

Also serves the built React/Vite SPA from frontend/dist on http://localhost:8000.
"""

from __future__ import annotations

import base64
import json
import mimetypes
import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal, Optional

import cv2
import numpy as np
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from backend.communication import get_hospital_phrases, synthesize_tts_mp3, translate_text_to_isl
from backend.config import (
    ALPHABET_DIR,
    ALPHABET_ISLRTC_DIR,
    ATTRIBUTIONS_FILE,
    DEFAULT_CONFIDENCE_THRESHOLD,
    DEFAULT_DYNAMIC_CONFIDENCE_THRESHOLD,
    DEFAULT_SMOOTHING_WINDOW,
    DEFAULT_STABILITY_REQUIRED,
    DOCS_DIR,
    EMERGENCY_DIR,
    EVAL_RESULTS_PATH,
    FRONTEND_DIST_DIR,
    LIBRARY_DIR,
    MANIFEST_FILE,
    NUMBERS_DIR,
    PROCESSED_DIR,
    SEQUENCE_LENGTH,
    SIGNS_DIR,
    WORD_VIDEOS_DIR,
)
from backend.gesture_library import build_unified_library
from backend.hand_tracker import HandTracker
from backend.metadata import SUPPORTED_LANGUAGES
from backend.predictor import ISLPredictor

# Global singletons loaded ONCE at startup
tracker: Optional[HandTracker] = None
predictor: Optional[ISLPredictor] = None
library_cache: Optional[dict] = None


def _get_library() -> dict:
    global library_cache
    if library_cache is None:
        static_labels = predictor.static_labels if (predictor and predictor.static_ready) else []
        dynamic_labels = predictor.dynamic_labels if (predictor and predictor.dynamic_ready) else []
        library_cache = build_unified_library(static_labels=static_labels, dynamic_labels=dynamic_labels)
    return library_cache


@asynccontextmanager
async def lifespan(app: FastAPI):
    global tracker, predictor, library_cache
    tracker = HandTracker(
        static_image_mode=False,
        max_num_hands=2,
        min_detection_confidence=0.4,
        min_tracking_confidence=0.4,
        model_complexity=1,
    )
    predictor = ISLPredictor()
    library_cache = None
    _get_library()  # Pre-warm unified library cache
    yield
    if tracker is not None:
        tracker.close()


app = FastAPI(
    title="Complete Indian Sign Language (ISL) System API",
    version="2.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class PredictRequest(BaseModel):
    image: str = Field(..., description="Base64-encoded image frame (data URL or raw base64).")
    mode: Literal["alphabet", "emergency"] = Field(default="alphabet")
    confidence_threshold: Optional[float] = Field(default=None, ge=0.1, le=0.99)
    smoothing_window: int = Field(default=DEFAULT_SMOOTHING_WINDOW, ge=1, le=15)
    stability_required: int = Field(default=DEFAULT_STABILITY_REQUIRED, ge=1, le=10)
    mirror: bool = Field(default=False, description="Whether to horizontally mirror frame before inference.")


class TranslateRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=600)
    language: str = Field(default="en")


class TTSRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=400)
    lang: str = Field(default="en")


def decode_base64_image(data: str) -> Optional[np.ndarray]:
    if not data:
        return None
    if "," in data:
        data = data.split(",", 1)[1]
    try:
        raw = base64.b64decode(data)
        arr = np.frombuffer(raw, dtype=np.uint8)
        return cv2.imdecode(arr, cv2.IMREAD_COLOR)
    except Exception:
        return None


def _read_json(path: Path) -> dict:
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


@app.get("/api/health")
def health():
    lib = _get_library()
    return {
        "status": "ok",
        "timestamp": time.time(),
        "static_model_loaded": bool(predictor and predictor.static_ready),
        "dynamic_model_loaded": bool(predictor and predictor.dynamic_ready),
        "mediapipe_ready": bool(tracker and tracker.available),
        "library_total": lib["total"],
        "live_supported_count": lib["live_supported_count"],
    }


@app.get("/api/diagnostics")
def diagnostics():
    dataset_stats = _read_json(PROCESSED_DIR / "dataset_stats.json")
    manifest = _read_json(MANIFEST_FILE)
    live_eval = _read_json(EVAL_RESULTS_PATH)
    lib = _get_library()
    hospital = get_hospital_phrases()

    return {
        "api": {"status": "ok", "message": "Unified ISL API is responding normally."},
        "mediapipe": {
            "status": "ok" if (tracker and tracker.available) else "error",
            "message": (
                "MediaPipe Hands (2-hand tracking, 128-dim normalization) is ready."
                if (tracker and tracker.available)
                else (tracker.error if tracker else "Not initialized")
            ),
        },
        "models": {
            "static": {
                "loaded": bool(predictor and predictor.static_ready),
                "backend": predictor.static_backend if predictor else None,
                "num_classes": len(predictor.static_labels) if predictor else 0,
                "classes": predictor.static_labels if predictor else [],
                "metrics": predictor.metrics.get("static", {}) if predictor else {},
            },
            "dynamic": {
                "loaded": bool(predictor and predictor.dynamic_ready),
                "backend": predictor.dynamic_backend if predictor else None,
                "num_classes": len(predictor.dynamic_labels) if predictor else 0,
                "classes": predictor.dynamic_labels if predictor else [],
                "sequence_length": SEQUENCE_LENGTH,
                "metrics": predictor.metrics.get("dynamic", {}) if predictor else {},
            },
        },
        "live_verification": live_eval or None,
        "dataset": {
            "available": bool(dataset_stats),
            "static": dataset_stats.get("static", {}),
            "dynamic": dataset_stats.get("dynamic", {}),
            "manifest": manifest.get("datasets", {}),
            "library_counts": {
                "total": lib["total"],
                "live_supported": lib["live_supported_count"],
                "video_backed": lib["video_backed_count"],
                "image_backed": lib["image_backed_count"],
                "dictionary_only": lib["dictionary_only_count"],
                "hospital_phrases": hospital["total_all"],
                "by_category": lib["category_counts"],
            },
        },
    }


@app.get("/api/model/info")
def model_info():
    manifest = _read_json(MANIFEST_FILE)
    dataset_stats = _read_json(PROCESSED_DIR / "dataset_stats.json")
    live_eval = _read_json(EVAL_RESULTS_PATH)
    lib = _get_library()
    return {
        "static": {
            "loaded": bool(predictor and predictor.static_ready),
            "backend": predictor.static_backend if predictor else None,
            "classes": predictor.static_labels if predictor else [],
            "metrics": predictor.metrics.get("static", {}) if predictor else {},
            "default_threshold": DEFAULT_CONFIDENCE_THRESHOLD,
        },
        "dynamic": {
            "loaded": bool(predictor and predictor.dynamic_ready),
            "backend": predictor.dynamic_backend if predictor else None,
            "classes": predictor.dynamic_labels if predictor else [],
            "metrics": predictor.metrics.get("dynamic", {}) if predictor else {},
            "default_threshold": DEFAULT_DYNAMIC_CONFIDENCE_THRESHOLD,
            "sequence_length": SEQUENCE_LENGTH,
        },
        "live_verification": live_eval or None,
        "priority_audit": lib["priority_audit"],
        "datasets": manifest.get("datasets", {}),
        "dataset_stats": dataset_stats,
        "attributions_available": ATTRIBUTIONS_FILE.exists(),
    }


@app.get("/api/languages")
def languages():
    return SUPPORTED_LANGUAGES


@app.get("/api/library")
def get_library(
    q: str = Query(default="", max_length=120),
    category: str = Query(default="all"),
    live_only: bool = Query(default=False),
    media_only: bool = Query(default=False),
):
    lib = _get_library()
    entries = lib["gestures"]

    if category and category.lower() != "all":
        entries = [e for e in entries if e["category"].lower() == category.lower()]
    if live_only:
        entries = [e for e in entries if e["live_supported"]]
    if media_only:
        entries = [e for e in entries if e.get("video_url") or e.get("image_url")]
    if q.strip():
        needle = q.strip().lower()
        entries = [
            e for e in entries
            if needle in " ".join([
                str(e.get("label", "")),
                str(e.get("display_name", "")),
                str(e.get("meaning", "")),
                str(e.get("category", "")),
                str(e.get("explanation", "")),
                str((e.get("translations") or {}).get("en", "")),
                str((e.get("translations") or {}).get("hi", "")),
                str((e.get("translations") or {}).get("kn", "")),
                str((e.get("translations") or {}).get("ml", "")),
            ]).lower()
        ]

    return {
        "total": len(entries),
        "total_all": lib["total"],
        "live_supported_count": lib["live_supported_count"],
        "video_backed_count": lib["video_backed_count"],
        "image_backed_count": lib["image_backed_count"],
        "dictionary_only_count": lib["dictionary_only_count"],
        "categories": lib["categories"],
        "category_counts": lib["category_counts"],
        "priority_audit": lib["priority_audit"],
        "gestures": entries,
    }


@app.get("/api/library/item/{item_id}")
def get_library_item(item_id: str):
    lib = _get_library()
    for g in lib["gestures"]:
        if g["id"] == item_id or g["label"].lower() == item_id.lower():
            return g
    raise HTTPException(status_code=404, detail=f"Gesture '{item_id}' not found.")


@app.get("/api/priority-audit")
def priority_audit():
    lib = _get_library()
    audit = lib["priority_audit"]
    return {
        "total": len(audit),
        "live_recognized": sum(1 for a in audit if a["live_supported"]),
        "dictionary_video": sum(1 for a in audit if a["status"] == "dictionary_video"),
        "dictionary_guide": sum(1 for a in audit if a["status"] == "dictionary_guide"),
        "missing": sum(1 for a in audit if a["status"] == "missing"),
        "items": audit,
    }


@app.get("/api/learning/modules")
def learning_modules():
    """Serve structured learning packs connected directly to the central Gesture Library."""
    lib = _get_library()
    gestures = lib["gestures"]
    alphabets = [g for g in gestures if g["category"] == "Alphabets"]
    numbers = [g for g in gestures if g["category"] == "Numbers"]
    emergency = [g for g in gestures if g["category"] in {"Emergency", "Medical"} and (g.get("image_url") or g.get("video_url"))]
    words = [g for g in gestures if g["category"] in {"Greetings", "Daily Communication", "Common Words", "Important Phrases"} and g.get("video_url")]
    return {
        "alphabets": alphabets,
        "numbers": numbers,
        "emergency": emergency,
        "words": words,
        "summary": {
            "alphabets": len(alphabets),
            "numbers": len(numbers),
            "emergency": len(emergency),
            "words": len(words),
            "live_practice_supported": sum(1 for g in (alphabets + emergency) if g["live_supported"]),
        },
    }


@app.get("/api/communication/hospital-phrases")
def hospital_phrases(
    q: str = Query(default="", max_length=120),
    category: str = Query(default="all"),
    urgency: str = Query(default="all"),
):
    return get_hospital_phrases(query=q, category=category, urgency=urgency)


@app.post("/api/communication/translate")
def text_to_isl(req: TranslateRequest):
    lib = _get_library()
    return translate_text_to_isl(req.text, req.language, lib)


@app.post("/api/communication/tts")
def tts_mp3(req: TTSRequest):
    audio = synthesize_tts_mp3(req.text, req.lang)
    if not audio:
        return JSONResponse(
            {"error": "Server-side gTTS unavailable (offline or network blocked). Use browser Web Speech API."},
            status_code=503,
        )
    return Response(content=audio, media_type="audio/mpeg")


# Safe static media serving across all three preserved repositories' assets
_MEDIA_ROOTS: dict[str, Path] = {
    "alphabet": ALPHABET_DIR,
    "alphabet_islrtc": ALPHABET_ISLRTC_DIR,
    "numbers": NUMBERS_DIR,
    "emergency": EMERGENCY_DIR,
    "word_videos": WORD_VIDEOS_DIR,
    "signs": SIGNS_DIR,
    "docs": DOCS_DIR,
}


@app.get("/api/media/{bucket}/{file_path:path}")
def serve_media(bucket: str, file_path: str):
    base = _MEDIA_ROOTS.get(bucket)
    if base is None:
        raise HTTPException(status_code=400, detail="Invalid media bucket.")
    resolved_base = base.resolve()
    target = (resolved_base / file_path).resolve()
    try:
        target.relative_to(resolved_base)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid media path.")
    if not target.exists() or not target.is_file():
        raise HTTPException(status_code=404, detail="Media file not found.")
    media_type, _ = mimetypes.guess_type(str(target))
    return FileResponse(target, media_type=media_type or "application/octet-stream")


# Keep Aafia's original image endpoint path for backwards compatibility
@app.get("/api/library/image/{category}/{filename}")
def get_legacy_library_image(category: str, filename: str):
    if category not in {"alphabet", "emergency"}:
        raise HTTPException(status_code=400, detail="Invalid library category.")
    return serve_media(category, filename)


@app.get("/api/attributions")
def attributions():
    if not ATTRIBUTIONS_FILE.exists():
        return {"content": "Attribution file not found."}
    return {"content": ATTRIBUTIONS_FILE.read_text(encoding="utf-8")}


@app.post("/api/reset")
def reset_prediction_buffer():
    if predictor is not None:
        predictor.reset_buffers()
    return {"status": "ok", "message": "Smoothing buffers reset."}


@app.post("/api/predict")
def predict(req: PredictRequest):
    if tracker is None or not tracker.available:
        raise HTTPException(status_code=503, detail="MediaPipe hand tracker is unavailable.")
    if predictor is None:
        raise HTTPException(status_code=503, detail="Prediction engine is not initialized.")

    t0 = time.perf_counter()
    img = decode_base64_image(req.image)
    if img is None:
        raise HTTPException(status_code=400, detail="Invalid image frame payload.")

    if req.mirror:
        img = cv2.flip(img, 1)

    features, landmarks, hand_count = tracker.extract(img)
    if features is None or hand_count == 0:
        return {
            "status": "no_hand",
            "mode": req.mode,
            "recognized": False,
            "label": "NO HAND DETECTED",
            "display_text": "Show Hand(s) to Camera",
            "confidence": 0.0,
            "hand_count": 0,
            "landmarks": [],
            "top_predictions": [],
            "latency_ms": round((time.perf_counter() - t0) * 1000, 1),
        }

    if req.mode == "emergency":
        threshold = (
            req.confidence_threshold
            if req.confidence_threshold is not None
            else DEFAULT_DYNAMIC_CONFIDENCE_THRESHOLD
        )
        result = predictor.predict_dynamic(features, confidence_threshold=threshold)
    else:
        threshold = (
            req.confidence_threshold
            if req.confidence_threshold is not None
            else DEFAULT_CONFIDENCE_THRESHOLD
        )
        result = predictor.predict_static(
            features,
            confidence_threshold=threshold,
            smoothing_window=req.smoothing_window,
            stability_required=req.stability_required,
        )

    result["hand_count"] = hand_count
    result["landmarks"] = landmarks
    result["latency_ms"] = round((time.perf_counter() - t0) * 1000, 1)
    return result


# Serve built React frontend for single-command local launch on http://localhost:8000
if FRONTEND_DIST_DIR.exists():
    assets_dir = FRONTEND_DIST_DIR / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

    @app.get("/{full_path:path}")
    def serve_spa(full_path: str):
        if full_path.startswith("api/"):
            return JSONResponse({"detail": "API endpoint not found"}, status_code=404)
        candidate = (FRONTEND_DIST_DIR / full_path).resolve()
        if full_path and candidate.exists() and candidate.is_file() and FRONTEND_DIST_DIR.resolve() in candidate.parents:
            return FileResponse(candidate)
        return FileResponse(FRONTEND_DIST_DIR / "index.html")
