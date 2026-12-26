"""Comprehensive automated demo-readiness audit for isl_app."""

from __future__ import annotations

import base64
import sys
from pathlib import Path

import cv2
import numpy as np
from fastapi.testclient import TestClient

APP_ROOT = Path(__file__).resolve().parent.parent
if str(APP_ROOT) not in sys.path:
    sys.path.insert(0, str(APP_ROOT))

import backend.main as m


def main() -> int:
    failures = []
    with TestClient(m.app) as c:
        # 1. Health & Diagnostics
        h = c.get("/api/health").json()
        print("HEALTH:", h)
        for key in ("static_model_loaded", "dynamic_model_loaded", "mediapipe_ready"):
            if not h.get(key):
                failures.append(f"Health check failed: {key}={h.get(key)}")

        # 2. Check EVERY media URL referenced in /api/library
        lib = c.get("/api/library").json()
        print(
            f"LIBRARY: total={lib['total_all']} live={lib['live_supported_count']} "
            f"videos={lib['video_backed_count']} images={lib['image_backed_count']}"
        )
        media_urls = set()
        for g in lib["gestures"]:
            for k in ("image_url", "alt_image_url", "video_url"):
                if g.get(k):
                    media_urls.add(g[k])

        broken_media = []
        for url in sorted(media_urls):
            r = c.get(url)
            if r.status_code != 200 or len(r.content) == 0:
                broken_media.append((url, r.status_code, len(r.content)))

        print(f"MEDIA_CHECK: checked={len(media_urls)} broken={len(broken_media)}")
        if broken_media:
            for item in broken_media[:20]:
                print("  BROKEN:", item)
            failures.append(f"{len(broken_media)} broken media URLs")

        # 3. Blank frame rejection
        m.predictor.reset_buffers()
        blank = np.zeros((240, 320, 3), dtype=np.uint8)
        _, buf = cv2.imencode(".jpg", blank)
        r_blank = c.post(
            "/api/predict",
            json={"image": base64.b64encode(buf.tobytes()).decode(), "mode": "alphabet"},
        ).json()
        print(f"BLANK_FRAME: status={r_blank['status']} | display={r_blank['display_text']!r}")
        if r_blank["status"] != "no_hand" or r_blank["recognized"]:
            failures.append(f"Blank frame not rejected properly: {r_blank}")

        # 4. Low-confidence rejection test using Z.jpg at default 0.60 threshold
        m.predictor.reset_buffers()
        z_b64 = base64.b64encode((APP_ROOT / "data/library/alphabet/Z.jpg").read_bytes()).decode()
        r_z = c.post(
            "/api/predict",
            json={
                "image": z_b64,
                "mode": "alphabet",
                "confidence_threshold": 0.60,
                "smoothing_window": 1,
                "stability_required": 1,
            },
        ).json()
        print(
            f"LOW_CONF_Z@0.60: status={r_z['status']} | display={r_z['display_text']!r} "
            f"| conf={r_z['confidence']} | raw_candidate={r_z.get('raw_candidate')}"
        )
        if r_z["status"] == "low_confidence" and "Sign Not Recognized" not in r_z["display_text"]:
            failures.append(f"Wrong low-confidence message: {r_z['display_text']}")

        # 5. Dynamic 8 emergency classes pipeline test (static jpg repeated 30 frames to verify model execution only!)
        print("EMERGENCY_PIPELINE_CHECK (30x repeated still JPG — NOT live motion accuracy!):")
        emerg_dir = APP_ROOT / "data/library/emergency"
        for ef in sorted(emerg_dir.glob("*.jpg")):
            m.predictor.reset_buffers()
            eb64 = base64.b64encode(ef.read_bytes()).decode()
            out = None
            for _ in range(30):
                out = c.post(
                    "/api/predict",
                    json={"image": eb64, "mode": "emergency", "confidence_threshold": 0.65},
                ).json()
            print(
                f"  {ef.stem:10s} -> status={out['status']:14s} label={out['label']:18s} "
                f"conf={out['confidence']:.4f} hands={out.get('hand_count', 0)}"
            )
            if out["status"] == "model_not_loaded":
                failures.append("Dynamic model not loaded")

        # 6. Unknown / random noise frame check
        m.predictor.reset_buffers()
        rng = np.random.default_rng(42)
        noise = rng.integers(0, 255, size=(240, 320, 3), dtype=np.uint8)
        _, nbuf = cv2.imencode(".jpg", noise)
        r_noise = c.post(
            "/api/predict",
            json={"image": base64.b64encode(nbuf.tobytes()).decode(), "mode": "alphabet"},
        ).json()
        print(f"NOISE_FRAME: status={r_noise['status']} | recognized={r_noise['recognized']}")
        if r_noise["recognized"]:
            failures.append(f"Random noise frame falsely recognized: {r_noise}")

        # 7. Dictionary search (EN / HI / KN), Learning, Hospital, Translate, Docs, SPA
        q_en = c.get("/api/library?q=help").json()["total"]
        q_hi = c.get("/api/library?q=मदद").json()["total"]
        q_kn = c.get("/api/library?q=ಸಹಾಯ").json()["total"]
        print(f"DICT_SEARCH: help={q_en} | मदद={q_hi} | ಸಹಾಯ={q_kn}")
        if min(q_en, q_hi, q_kn) < 1:
            failures.append("Multilingual dictionary search returned 0 results")

        learn_sum = c.get("/api/learning/modules").json()["summary"]
        print("LEARNING_SUMMARY:", learn_sum)

        hosp_all = c.get("/api/communication/hospital-phrases").json()["total_all"]
        hosp_oxy = c.get("/api/communication/hospital-phrases?q=oxygen").json()["total"]
        print(f"HOSPITAL: total={hosp_all} | search(oxygen)={hosp_oxy}")
        if hosp_all != 115 or hosp_oxy < 1:
            failures.append("Hospital phrases check failed")

        tx = c.post(
            "/api/communication/translate",
            json={"text": "Good morning doctor help water 5 xyz", "language": "en"},
        ).json()
        print(f"TRANSLATE: {tx['gloss_sentence']} | coverage={tx['coverage']}")
        if len(tx["sequence"]) < 5:
            failures.append("Text-to-ISL translation returned too few steps")

        # 8. Diagnostics, model info, attributions, SPA root
        for ep in ("/api/diagnostics", "/api/model/info", "/api/attributions", "/api/priority-audit", "/"):
            r = c.get(ep)
            if r.status_code != 200:
                failures.append(f"Endpoint {ep} returned {r.status_code}")

        # 9. Verify gTTS endpoint handles request cleanly (either 200 MP3 or honest 503 fallback)
        r_tts = c.post("/api/communication/tts", json={"text": "Hello", "lang": "en"})
        print(f"TTS_ENDPOINT: status={r_tts.status_code} content_type={r_tts.headers.get('content-type')}")
        if r_tts.status_code not in (200, 503):
            failures.append(f"Unexpected TTS status: {r_tts.status_code}")

    print("\nSUMMARY:", "ALL CHECKS PASSED" if not failures else f"FAILURES: {failures}")
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
