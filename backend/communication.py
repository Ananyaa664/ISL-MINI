"""
Unified Communication Service combining:
  - Mehek's ISL Connect Hospital Mode (115 clinical phrases across 12 wards, EN/HI/KN)
  - Mehek's Speech-to-Sign Vocabulary (206 entries across 10 categories)
  - Ananya's Text-to-ISL Gloss Processor (maps EN/HI/KN text to verified video signs + A-Z fingerspelling)
  - Optional server-side gTTS audio synthesis (with clean fallback notice when offline)
"""

from __future__ import annotations

import io
import json
import re
from typing import Optional

from backend.config import HOSPITAL_PHRASES_FILE, SPEECH_TO_SIGN_FILE

HOSPITAL_CATEGORY_LABELS = {
    "emergency_urgent": "Emergency & Urgent",
    "symptoms_pain": "Symptoms & Pain",
    "doctor_patient_dialogue": "Doctor-Patient Dialogue",
    "nursing_assistance": "Nursing Assistance",
    "medication_pharmacy": "Medication & Pharmacy",
    "diagnostic_tests": "Diagnostic Tests",
    "vital_signs_monitoring": "Vital Signs & Monitoring",
    "food_diet": "Food & Diet",
    "mobility_comfort": "Mobility & Comfort",
    "hygiene_restroom": "Hygiene & Restroom",
    "discharge_admin": "Discharge & Admin",
    "pediatric_maternal": "Pediatric & Maternal",
}

BODY_AREAS = [
    {"id": "head", "label": "Head", "hi": "सिर", "kn": "ತಲೆ"},
    {"id": "chest", "label": "Chest", "hi": "सीना", "kn": "ಎದೆ"},
    {"id": "stomach", "label": "Stomach", "hi": "पेट", "kn": "ಹೊಟ್ಟೆ"},
    {"id": "back", "label": "Back", "hi": "पीठ", "kn": "ಬೆನ್ನು"},
    {"id": "left_arm", "label": "Left Arm", "hi": "बायां हाथ", "kn": "ಎಡ ಕೈ"},
    {"id": "right_arm", "label": "Right Arm", "hi": "दायां हाथ", "kn": "ಬಲ ಕೈ"},
    {"id": "legs", "label": "Legs", "hi": "पैर", "kn": "ಕಾಲು"},
    {"id": "throat", "label": "Throat", "hi": "गला", "kn": "ಗಂಟಲು"},
]

STOP_WORDS = {
    "a", "an", "the", "is", "am", "are", "was", "were", "be", "been",
    "to", "of", "in", "on", "at", "for", "and", "or", "with", "do", "does",
    "did", "please", "very", "my", "me",
}


def _load_json(path, default):
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def get_hospital_phrases(query: str = "", category: str = "all", urgency: str = "all") -> dict:
    data = _load_json(HOSPITAL_PHRASES_FILE, {})
    phrases = data.get("phrases", []) if isinstance(data, dict) else []
    q = (query or "").strip().lower()
    cat = (category or "all").strip().lower()
    urg = (urgency or "all").strip().lower()

    filtered = []
    for p in phrases:
        if cat != "all" and str(p.get("category", "")).lower() != cat:
            continue
        if urg != "all" and str(p.get("urgency", "")).lower() != urg:
            continue
        if q:
            hay = " ".join([
                str(p.get("english", "")),
                str(p.get("hindi", "")),
                str(p.get("kannada", "")),
                str(p.get("sign_sequence", "")),
                " ".join(p.get("keywords", []) or []),
            ]).lower()
            if q not in hay:
                continue
        filtered.append({
            **p,
            "category_label": HOSPITAL_CATEGORY_LABELS.get(
                p.get("category", ""), str(p.get("category", "")).replace("_", " ").title()
            ),
        })

    return {
        "total": len(filtered),
        "total_all": len(phrases),
        "categories": [
            {"id": k, "label": v} for k, v in HOSPITAL_CATEGORY_LABELS.items()
        ],
        "body_areas": BODY_AREAS,
        "phrases": filtered,
        "source": "Mehek ISL Connect (hospital_phrases.json — 115 clinical phrases)",
    }


def _normalize_text(text: str) -> str:
    cleaned = re.sub(r"[^\w\s\u0900-\u097F\u0C80-\u0CFF]", " ", text.lower())
    return re.sub(r"\s+", " ", cleaned).strip()


def translate_text_to_isl(text: str, language: str, library_data: dict) -> dict:
    """
    Convert English / Hindi / Kannada text into an ordered ISL sign sequence:
      - First matches multi-word phrases & single words against the unified Gesture Library
        (preferring entries backed by real MP4 videos or verified images).
      - Falls back to A-Z fingerspelling cards when a word isn't in the library.
    """
    raw = (text or "").strip()
    if not raw:
        return {"input_text": "", "language": language, "tokens": [], "sequence": [], "coverage": {}}

    norm = _normalize_text(raw)
    gestures = library_data.get("gestures", [])

    # Build lookup index by uppercase English label, display name, HI, and KN
    lookup: dict[str, dict] = {}
    for g in gestures:
        if g["category"] == "Alphabets" or g["category"] == "Numbers":
            continue
        lbl = g["label"].upper().strip()
        disp = g["display_name"].upper().strip()
        hi = str(g.get("translations", {}).get("hi") or "").strip().lower()
        kn = str(g.get("translations", {}).get("kn") or "").strip().lower()

        def _prefer(key: str, item: dict):
            if not key:
                return
            existing = lookup.get(key)
            if not existing:
                lookup[key] = item
                return
            # Prefer video > image > live_supported > text
            score_new = (3 if item.get("video_url") else 0) + (2 if item.get("image_url") else 0) + (1 if item.get("live_supported") else 0)
            score_old = (3 if existing.get("video_url") else 0) + (2 if existing.get("image_url") else 0) + (1 if existing.get("live_supported") else 0)
            if score_new > score_old:
                lookup[key] = item

        _prefer(lbl.lower(), g)
        _prefer(disp.lower(), g)
        for part in re.split(r"[/,]", disp.lower()):
            _prefer(part.strip(), g)
        if hi:
            for part in re.split(r"[/,]", hi):
                _prefer(part.strip(), g)
        if kn:
            for part in re.split(r"[/,]", kn):
                _prefer(part.strip(), g)

    # Alphabet map for fingerspelling fallback
    alpha_map = {g["label"].upper(): g for g in gestures if g["category"] == "Alphabets"}
    num_map = {g["label"]: g for g in gestures if g["category"] == "Numbers"}

    # Greedy longest-phrase match (up to 3 words)
    words = norm.split()
    sequence = []
    gloss_tokens = []
    i = 0
    matched_video = 0
    matched_image = 0
    matched_guide = 0
    fingerspelled_words = 0

    while i < len(words):
        hit = None
        hit_len = 0
        for n in (3, 2, 1):
            if i + n <= len(words):
                cand = " ".join(words[i:i + n])
                if cand in lookup:
                    hit = lookup[cand]
                    hit_len = n
                    break
        if hit:
            gloss_tokens.append(hit["label"])
            has_vid = bool(hit.get("video_url"))
            has_img = bool(hit.get("image_url"))
            if has_vid:
                matched_video += 1
            elif has_img:
                matched_image += 1
            else:
                matched_guide += 1
            sequence.append({
                "token": hit["label"],
                "display_name": hit["display_name"],
                "match_type": "word_video" if has_vid else ("word_image" if has_img else "word_guide"),
                "video_url": hit.get("video_url"),
                "image_url": hit.get("image_url"),
                "explanation": hit.get("explanation"),
                "live_supported": hit.get("live_supported", False),
                "translations": hit.get("translations", {}),
            })
            i += hit_len
            continue

        word = words[i]
        # Skip pure English grammar fillers for closer ISL gloss order (keep if single word)
        if word in STOP_WORDS and len(words) > 1 and word not in {"i", "you"}:
            i += 1
            continue

        if word.isdigit() and word in num_map:
            ng = num_map[word]
            gloss_tokens.append(ng["label"])
            matched_image += 1
            sequence.append({
                "token": ng["label"],
                "display_name": ng["display_name"],
                "match_type": "number_image",
                "video_url": None,
                "image_url": ng.get("image_url"),
                "explanation": ng.get("explanation"),
                "live_supported": False,
                "translations": ng.get("translations", {}),
            })
            i += 1
            continue

        # Fingerspell ASCII words letter by letter using verified A-Z images
        ascii_letters = [c.upper() for c in word if c.isascii() and c.isalpha()]
        if ascii_letters:
            fingerspelled_words += 1
            gloss_tokens.append(f"FS:{word.upper()}")
            letters_payload = []
            for ch in ascii_letters:
                ag = alpha_map.get(ch)
                if ag:
                    letters_payload.append({
                        "letter": ch,
                        "image_url": ag.get("image_url"),
                        "alt_image_url": ag.get("alt_image_url"),
                    })
            sequence.append({
                "token": word.upper(),
                "display_name": f"Fingerspell: {word.upper()}",
                "match_type": "fingerspell",
                "video_url": None,
                "image_url": letters_payload[0]["image_url"] if letters_payload else None,
                "letters": letters_payload,
                "explanation": f"Spell '{word.upper()}' using ISL fingerspelling letters.",
                "live_supported": True,
                "translations": {"en": word, "hi": word, "kn": word},
            })
        else:
            gloss_tokens.append(word.upper())
            matched_guide += 1
            sequence.append({
                "token": word.upper(),
                "display_name": word,
                "match_type": "text_only",
                "video_url": None,
                "image_url": None,
                "explanation": "No verified ISL video/image available locally for this word yet.",
                "live_supported": False,
                "translations": {"en": word, "hi": word, "kn": word},
            })
        i += 1

    return {
        "input_text": raw,
        "normalized_text": norm,
        "language": language,
        "gloss_tokens": gloss_tokens,
        "gloss_sentence": " + ".join(gloss_tokens),
        "sequence": sequence,
        "coverage": {
            "total_steps": len(sequence),
            "video_backed": matched_video,
            "image_backed": matched_image,
            "guide_only": matched_guide,
            "fingerspelled_words": fingerspelled_words,
        },
    }


def synthesize_tts_mp3(text: str, lang: str = "en") -> Optional[bytes]:
    """Optional server-side gTTS synthesis (EN/HI/KN/ML) returning MP3 bytes, or None if unavailable/offline."""
    clean = (text or "").strip()
    if not clean:
        return None
    supported = {"en": "en", "hi": "hi", "kn": "kn", "ml": "ml"}
    gtts_lang = supported.get(lang.lower()[:2], "en")
    try:
        from gtts import gTTS

        buf = io.BytesIO()
        tts = gTTS(text=clean[:400], lang=gtts_lang, slow=False)
        tts.write_to_fp(buf)
        return buf.getvalue()
    except Exception:
        return None
