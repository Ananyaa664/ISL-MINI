"""
Central Unified Gesture Library combining all three team contributions:
  1. Aafia's trained live-recognition classes (26 A-Z + 8 Emergency words) + RealSign/Mendeley images
  2. Ananya's ISL Dictionary (26 ISLRTC alphabet PNGs, 10 ISLRTC number PNGs, 15 word MP4s,
     75 categorized INCLUDE/ISLRTC sign MP4 videos + posters, and isl_vocabulary.json metadata)
  3. Mehek's ISL Connect vocabulary (speech_to_sign_vocab.json — 206 entries with EN/HI/KN descriptions)

Strict Integrity Rules:
  - A dictionary entry is NOT automatically advertised as live-recognizable.
  - `live_supported` is True ONLY for labels actually present in the loaded trained models.
  - Zero fabricated labels, accuracies, or media URLs (only files verified present on disk are linked).
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Optional

from backend.config import (
    ALPHABET_DIR,
    ALPHABET_ISLRTC_DIR,
    EMERGENCY_DIR,
    ISL_VOCAB_FILE,
    NUMBERS_DIR,
    PRIORITY_WORDS,
    SIGNS_DIR,
    SIGNS_MANIFEST_FILE,
    SPEECH_TO_SIGN_FILE,
    WORD_VIDEOS_DIR,
)
from backend.metadata import ALPHABET_EXPLANATIONS, EMERGENCY_METADATA

UNIFIED_CATEGORIES = [
    "Alphabets",
    "Numbers",
    "Greetings",
    "Emergency",
    "Medical",
    "Daily Communication",
    "Common Words",
    "Important Phrases",
]

NUMBER_TRANSLATIONS: dict[str, dict[str, str]] = {
    "0": {"en": "Zero (0)", "hi": "शून्य (0)", "kn": "ಸೊನ್ನೆ (0)", "ml": "പൂജ്യം (0)"},
    "1": {"en": "One (1)", "hi": "एक (1)", "kn": "ಒಂದು (1)", "ml": "ഒന്ന് (1)"},
    "2": {"en": "Two (2)", "hi": "दो (2)", "kn": "ಎರಡು (2)", "ml": "രണ്ട് (2)"},
    "3": {"en": "Three (3)", "hi": "तीन (3)", "kn": "ಮೂರು (3)", "ml": "മൂന്ന് (3)"},
    "4": {"en": "Four (4)", "hi": "चार (4)", "kn": "ನಾಲ್ಕು (4)", "ml": "നാല് (4)"},
    "5": {"en": "Five (5)", "hi": "पाँच (5)", "kn": "ಐದು (5)", "ml": "അഞ്ച് (5)"},
    "6": {"en": "Six (6)", "hi": "छह (6)", "kn": "ಆರು (6)", "ml": "ആറ് (6)"},
    "7": {"en": "Seven (7)", "hi": "सात (7)", "kn": "ಏಳು (7)", "ml": "ഏഴ് (7)"},
    "8": {"en": "Eight (8)", "hi": "आठ (8)", "kn": "ಎಂಟು (8)", "ml": "എട്ട് (8)"},
    "9": {"en": "Nine (9)", "hi": "नौ (9)", "kn": "ಒಂಬತ್ತು (9)", "ml": "ഒമ്പത് (9)"},
}

NUMBER_DESCRIPTIONS: dict[str, str] = {
    "0": "Hold your dominant hand forward and curl thumb and fingers together to form a clean closed ring representing 0.",
    "1": "Extend the index finger straight upward with the thumb and remaining fingers curled into the palm.",
    "2": "Extend index and middle fingers upward in a clear 'V' shape with other fingers curled.",
    "3": "Extend index, middle, and ring fingers upward (or thumb, index, middle depending on regional ISL convention) with remaining fingers folded.",
    "4": "Extend all four fingers (index through pinky) straight upward while folding the thumb across the palm.",
    "5": "Hold the dominant hand open with all five fingers spread naturally facing forward.",
    "6": "Extend pinky finger upward (standard ISL 6 handshape) or use the two-hand convention shown in the ISLRTC chart.",
    "7": "Hold your hand open and bend the ring finger slightly forward while extending other fingers as shown in the ISLRTC chart.",
    "8": "Bend the middle finger forward/downward from an open hand as shown in the ISLRTC 0-9 chart.",
    "9": "Curl the index finger into a loop meeting the thumb (or bend the index finger) as illustrated in the ISLRTC chart.",
}

_MEDICAL_WORDS = {
    "DOCTOR", "HOSPITAL", "MEDICINE", "PAIN", "FEVER", "NURSE", "AMBULANCE",
    "BLOOD", "BREATHE", "COUGH", "HEADACHE", "INJECTION", "TABLET", "PILL",
    "OXYGEN", "SICK", "ILL", "INJURY", "BANDAGE", "ALLERGY", "VOMIT",
    "DIZZY", "CHEST", "STOMACH", "HEART", "PRESSURE", "TEMPERATURE", "CLINIC",
    "PHARMACY", "X-RAY", "TEST", "OPERATION", "SURGERY", "PREGNANT",
}
_EMERGENCY_WORDS = {
    "HELP", "ACCIDENT", "THIEF", "EMERGENCY", "DANGER", "FIRE", "POLICE",
    "CALL", "HOT", "LOSE", "STOP", "URGENT", "BLEEDING", "FAINT", "SOS",
}
_GREETING_WORDS = {
    "HELLO", "HI", "NAMASTE", "GOOD MORNING", "GOOD AFTERNOON", "GOOD EVENING",
    "GOOD NIGHT", "GOODBYE", "BYE", "WELCOME", "HOW ARE YOU", "EXCUSE ME",
    "THANK YOU", "PLEASE", "SORRY", "CONGRATULATIONS",
}
_DAILY_COMM_WORDS = {
    "YES", "NO", "WAIT", "STOP", "SLOW", "AGAIN", "UNDERSTAND", "SPEAK",
    "LISTEN", "SIGN LANGUAGE", "NAME", "WHAT", "WHERE", "WHEN", "WHO", "WHY",
    "HOW", "HOW MUCH", "I", "YOU", "WE", "HE / SHE", "MY", "YOUR",
}


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", text.strip().lower()).strip("_")


def _load_json(path: Path, default):
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def _classify_category(label: str, raw_cat: str = "") -> str:
    up = label.upper().strip()
    rc = (raw_cat or "").lower()
    if up in _MEDICAL_WORDS or "medical" in rc:
        if up in {"HELP", "ACCIDENT", "THIEF", "EMERGENCY", "DANGER", "FIRE", "POLICE", "HOT", "LOSE", "CALL"}:
            return "Emergency"
        return "Medical"
    if up in _EMERGENCY_WORDS or "emergency" in rc:
        return "Emergency"
    if up in _GREETING_WORDS or "greet" in rc:
        return "Greetings"
    if up in _DAILY_COMM_WORDS or rc in {"communication", "pronouns", "questions"}:
        return "Daily Communication"
    if " " in up and len(up.split()) >= 2:
        return "Important Phrases"
    if "number" in rc or "time" in rc:
        return "Numbers" if up.isdigit() else "Common Words"
    return "Common Words"


def build_unified_library(
    static_labels: Optional[list[str]] = None,
    dynamic_labels: Optional[list[str]] = None,
) -> dict:
    """Build the deduplicated central Gesture Library from all three repositories."""
    static_set = set(s.upper() for s in (static_labels or []))
    dynamic_set = set(d.upper() for d in (dynamic_labels or []))

    entries_by_key: dict[str, dict] = {}

    # Load auxiliary metadata from Ananya & Mehek
    vocab_list = _load_json(ISL_VOCAB_FILE, [])
    vocab_by_gloss: dict[str, dict] = {}
    vocab_by_id: dict[str, dict] = {}
    for v in vocab_list:
        if isinstance(v, dict):
            if v.get("id"):
                vocab_by_id[v["id"]] = v
            if v.get("gloss"):
                vocab_by_gloss[v["gloss"].upper().replace("-", " ")] = v
            for en_p in (v.get("phrases", {}).get("en") or []):
                vocab_by_gloss.setdefault(en_p.upper().strip(), v)

    mehek_data = _load_json(SPEECH_TO_SIGN_FILE, {})
    mehek_vocab = mehek_data.get("vocabulary", []) if isinstance(mehek_data, dict) else []
    mehek_by_word: dict[str, dict] = {}
    for m in mehek_vocab:
        if isinstance(m, dict) and m.get("word"):
            mehek_by_word[m["word"].upper().strip()] = m

    # 1. A-Z ALPHABETS (Aafia RealSign + Ananya ISLRTC)
    for code in range(ord("A"), ord("Z") + 1):
        ch = chr(code)
        realsign_img = ALPHABET_DIR / f"{ch}.jpg"
        islrtc_img = ALPHABET_ISLRTC_DIR / f"{ch}.png"
        m_info = mehek_by_word.get(f"LETTER {ch}") or mehek_by_word.get(ch) or {}

        image_url = (
            f"/api/media/alphabet/{ch}.jpg" if realsign_img.exists()
            else (f"/api/media/alphabet_islrtc/{ch}.png" if islrtc_img.exists() else None)
        )
        alt_image_url = f"/api/media/alphabet_islrtc/{ch}.png" if (realsign_img.exists() and islrtc_img.exists()) else None

        live = ch in static_set
        entries_by_key[ch] = {
            "id": f"alpha_{ch.lower()}",
            "label": ch,
            "display_name": f"Letter {ch}",
            "meaning": f"English Alphabet '{ch}' (ISL Fingerspelling)",
            "category": "Alphabets",
            "gesture_type": "static",
            "explanation": ALPHABET_EXPLANATIONS.get(ch, m_info.get("sign_description") or f"ISL fingerspelling sign for letter {ch}."),
            "translations": {
                "en": ch,
                "hi": m_info.get("hindi") or f"अक्षर {ch}",
                "kn": m_info.get("kannada") or f"ಅಕ್ಷರ {ch}",
                "ml": f"അക്ഷരം {ch}",
            },
            "image_url": image_url,
            "alt_image_url": alt_image_url,
            "video_url": None,
            "live_supported": live,
            "model_mode": "alphabet" if live else None,
            "verification_status": "model_trained_and_tested" if live else "reference_only",
            "source_dataset": "RealSign ISL Alphabet Dataset (CC0-1.0) & ISLRTC Chart",
            "contributor": "Aafia (Model + RealSign) & Ananya (ISLRTC Chart)",
        }

    # 2. NUMBERS 0-9 (Ananya ISLRTC)
    for digit in "0123456789":
        img = NUMBERS_DIR / f"{digit}.png"
        if not img.exists():
            continue
        entries_by_key[f"NUM_{digit}"] = {
            "id": f"num_{digit}",
            "label": digit,
            "display_name": f"Number {digit}",
            "meaning": f"Number {digit} in Indian Sign Language",
            "category": "Numbers",
            "gesture_type": "static",
            "explanation": NUMBER_DESCRIPTIONS.get(digit, f"ISL hand sign for number {digit}."),
            "translations": NUMBER_TRANSLATIONS[digit],
            "image_url": f"/api/media/numbers/{digit}.png",
            "alt_image_url": None,
            "video_url": None,
            "live_supported": False,
            "model_mode": None,
            "verification_status": "dictionary_verified_reference",
            "source_dataset": "ISLRTC Numbers in Indian Sign Language (PDF chart)",
            "contributor": "Ananya",
        }

    # 3. AAFIA'S 8 DYNAMIC EMERGENCY SIGNS (LIVE-RECOGNIZED!)
    for label, meta in EMERGENCY_METADATA.items():
        up = label.upper()
        img = EMERGENCY_DIR / f"{up}.jpg"
        live = up in dynamic_set
        entries_by_key[up] = {
            "id": f"emerg_{_slug(up)}",
            "label": up,
            "display_name": meta["display_name"],
            "meaning": meta["meaning"],
            "category": "Medical" if up == "DOCTOR" else "Emergency",
            "gesture_type": meta.get("gesture_type", "dynamic"),
            "explanation": meta["explanation"],
            "translations": meta["translations"],
            "image_url": f"/api/media/emergency/{up}.jpg" if img.exists() else None,
            "alt_image_url": None,
            "video_url": None,
            "live_supported": live,
            "model_mode": "emergency" if live else None,
            "verification_status": "model_trained_and_tested" if live else "reference_only",
            "source_dataset": "Emergency ISL Hand Gesture Video Dataset (DOI: 10.17632/2vfdm42337.1, CC BY 4.0)",
            "contributor": "Aafia (Model + Reference)",
        }

    # 4. ANANYA'S 15 STANDALONE WORD VIDEOS (assets/videos/isl_words/)
    word_video_map: dict[str, str] = {}
    if WORD_VIDEOS_DIR.exists():
        for vf in sorted(WORD_VIDEOS_DIR.glob("*.mp4")):
            key = vf.stem.upper().replace("_", " ")
            word_video_map[key] = f"/api/media/word_videos/{vf.name}"
            if key in entries_by_key and not entries_by_key[key]["video_url"]:
                entries_by_key[key]["video_url"] = word_video_map[key]

    # 5. ANANYA'S 75+ CATEGORIZED SIGN VIDEOS + POSTERS (data/signs/manifest.json)
    manifest = _load_json(SIGNS_MANIFEST_FILE, {})
    for entry in (manifest.get("entries") or []):
        if not isinstance(entry, dict):
            continue
        gloss_raw = str(entry.get("gloss") or "").upper().replace("-", " ").strip()
        display = str(entry.get("display_name") or gloss_raw.title()).strip()
        rel_media = str(entry.get("media_path") or "").lstrip("/")  # signs/greetings/...
        rel_poster = str(entry.get("poster_path") or "").lstrip("/")

        # Resolve local existence under data/signs/
        video_url = None
        if rel_media:
            sub = rel_media[len("signs/"):] if rel_media.startswith("signs/") else rel_media
            if (SIGNS_DIR / sub).is_file():
                video_url = f"/api/media/signs/{sub}"

        poster_url = None
        if rel_poster:
            sub_p = rel_poster[len("signs/"):] if rel_poster.startswith("signs/") else rel_poster
            if (SIGNS_DIR / sub_p).is_file():
                poster_url = f"/api/media/signs/{sub_p}"

        # Fallback to word_videos/<word>.mp4 if manifest video is missing locally
        if not video_url and gloss_raw in word_video_map:
            video_url = word_video_map[gloss_raw]

        # Skip if neither video nor poster exists
        if not video_url and not poster_url:
            continue

        # Attach rich EN/HI/KN translations & articulation from isl_vocabulary.json
        v_meta = vocab_by_id.get(entry.get("vocab_id", "")) or vocab_by_gloss.get(gloss_raw) or {}
        m_meta = mehek_by_word.get(gloss_raw) or {}

        hi_list = v_meta.get("phrases", {}).get("hi") or []
        kn_list = v_meta.get("phrases", {}).get("kn") or []
        artic = v_meta.get("articulation") or {}
        instructions_parts = []
        if artic.get("handedness"):
            instructions_parts.append(f"Hands: {artic['handedness']}")
        if artic.get("handshape"):
            instructions_parts.append(f"Shape: {artic['handshape']}")
        if artic.get("location"):
            instructions_parts.append(f"Location: {artic['location']}")
        if artic.get("movement"):
            instructions_parts.append(f"Movement: {artic['movement']}")
        if artic.get("nonManual"):
            instructions_parts.append(f"Expression: {artic['nonManual']}")
        explanation = " | ".join(instructions_parts) or m_meta.get("sign_description") or f"ISL sign for '{display}'."

        if gloss_raw in entries_by_key:
            # Enrich existing live-recognized entry without losing its model status!
            existing = entries_by_key[gloss_raw]
            if video_url and not existing["video_url"]:
                existing["video_url"] = video_url
            if poster_url and not existing["alt_image_url"]:
                existing["alt_image_url"] = poster_url
            existing["source_dataset"] = existing["source_dataset"] + " + " + str(entry.get("source") or "INCLUDE/ISLRTC")
            existing["contributor"] = existing["contributor"] + " + Ananya (Video)"
            continue

        cat = _classify_category(gloss_raw, entry.get("category", ""))
        hi_text = hi_list[0] if hi_list else (m_meta.get("hindi") or display)
        kn_text = kn_list[0] if kn_list else (m_meta.get("kannada") or display)

        entries_by_key[gloss_raw] = {
            "id": entry.get("sign_id") or f"sign_{_slug(gloss_raw)}",
            "label": gloss_raw,
            "display_name": display,
            "meaning": f"{display} — ISL sign",
            "category": cat,
            "gesture_type": "dynamic" if video_url else "static",
            "explanation": explanation,
            "translations": {
                "en": display,
                "hi": hi_text,
                "kn": kn_text,
                "ml": "",
            },
            "image_url": poster_url,
            "alt_image_url": None,
            "video_url": video_url,
            "live_supported": False,
            "model_mode": None,
            "verification_status": entry.get("verification_status") or "pending_human_validation",
            "source_dataset": f"{entry.get('source') or 'ISL Sign Library'} ({entry.get('licence') or 'verify licence'})",
            "contributor": "Ananya",
        }

    # Ensure standalone word videos not already added (e.g., HELLO if manifest differed) are included
    for key, vurl in word_video_map.items():
        if key not in entries_by_key:
            v_meta = vocab_by_gloss.get(key) or {}
            m_meta = mehek_by_word.get(key) or {}
            hi_list = v_meta.get("phrases", {}).get("hi") or []
            kn_list = v_meta.get("phrases", {}).get("kn") or []
            entries_by_key[key] = {
                "id": f"word_{_slug(key)}",
                "label": key,
                "display_name": key.title(),
                "meaning": f"{key.title()} — ISL word video",
                "category": _classify_category(key),
                "gesture_type": "dynamic",
                "explanation": m_meta.get("sign_description") or f"Indian Sign Language video demonstration for {key.title()}.",
                "translations": {
                    "en": key.title(),
                    "hi": hi_list[0] if hi_list else (m_meta.get("hindi") or key.title()),
                    "kn": kn_list[0] if kn_list else (m_meta.get("kannada") or key.title()),
                    "ml": "",
                },
                "image_url": None,
                "alt_image_url": None,
                "video_url": vurl,
                "live_supported": False,
                "model_mode": None,
                "verification_status": "dictionary_video_reference",
                "source_dataset": "Ananya ISL Word Video Collection (ISLRTC / INCLUDE / CISLR)",
                "contributor": "Ananya",
            }

    # 6. MEHEK'S VOCABULARY ENTRIES (text description only — clearly marked!)
    for m in mehek_vocab:
        if not isinstance(m, dict):
            continue
        word_raw = str(m.get("word") or "").strip()
        up = word_raw.upper()
        if not up or up.startswith("LETTER ") or (len(up) == 1 and up.isalpha()):
            continue
        if up.isdigit() and f"NUM_{up}" in entries_by_key:
            continue
        if up in entries_by_key:
            # Fill missing HI/KN if helpful
            ex = entries_by_key[up]
            if not ex["translations"].get("hi") and m.get("hindi"):
                ex["translations"]["hi"] = m["hindi"]
            if not ex["translations"].get("kn") and m.get("kannada"):
                ex["translations"]["kn"] = m["kannada"]
            continue

        cat = _classify_category(up, m.get("category", ""))
        entries_by_key[up] = {
            "id": f"mehek_{_slug(up)}",
            "label": up,
            "display_name": word_raw.title(),
            "meaning": f"{word_raw.title()} — ISL vocabulary guide",
            "category": cat,
            "gesture_type": "dynamic",
            "explanation": m.get("sign_description") or f"ISL sign guide for {word_raw}.",
            "translations": {
                "en": word_raw.title(),
                "hi": m.get("hindi") or word_raw.title(),
                "kn": m.get("kannada") or word_raw.title(),
                "ml": "",
            },
            "image_url": None,
            "alt_image_url": None,
            "video_url": None,
            "live_supported": False,
            "model_mode": None,
            "verification_status": "text_guide_only",
            "source_dataset": "Mehek ISL Connect Vocabulary (speech_to_sign_vocab.json)",
            "contributor": "Mehek",
        }

    # 7. ANANYA'S SPECIFICATION-ONLY ENTRIES (e.g., POLICE, GOOD — with EN/HI/KN + articulation)
    for v in vocab_list:
        if not isinstance(v, dict):
            continue
        gloss_raw = str(v.get("gloss") or "").upper().replace("-", " ").strip()
        if not gloss_raw or gloss_raw in entries_by_key:
            continue
        display = str(v.get("canonicalWord") or gloss_raw.title()).strip()
        hi_list = v.get("phrases", {}).get("hi") or []
        kn_list = v.get("phrases", {}).get("kn") or []
        artic = v.get("articulation") or {}
        parts = []
        if artic.get("handedness"):
            parts.append(f"Hands: {artic['handedness']}")
        if artic.get("handshape"):
            parts.append(f"Shape: {artic['handshape']}")
        if artic.get("location"):
            parts.append(f"Location: {artic['location']}")
        if artic.get("movement"):
            parts.append(f"Movement: {artic['movement']}")
        if artic.get("nonManual"):
            parts.append(f"Expression: {artic['nonManual']}")
        entries_by_key[gloss_raw] = {
            "id": v.get("id") or f"vocab_{_slug(gloss_raw)}",
            "label": gloss_raw,
            "display_name": display,
            "meaning": f"{display} — ISL articulation specification",
            "category": _classify_category(gloss_raw, v.get("category", "")),
            "gesture_type": "dynamic",
            "explanation": " | ".join(parts) or f"ISL sign specification for '{display}'.",
            "translations": {
                "en": display,
                "hi": hi_list[0] if hi_list else display,
                "kn": kn_list[0] if kn_list else display,
                "ml": "",
            },
            "image_url": None,
            "alt_image_url": None,
            "video_url": None,
            "live_supported": False,
            "model_mode": None,
            "verification_status": "text_guide_only",
            "source_dataset": "Ananya ISL Vocabulary Specification (isl_vocabulary.json)",
            "contributor": "Ananya",
        }

    # Build ordered list
    cat_rank = {c: i for i, c in enumerate(UNIFIED_CATEGORIES)}
    entries = sorted(
        entries_by_key.values(),
        key=lambda e: (cat_rank.get(e["category"], 99), 0 if e["live_supported"] else 1, e["display_name"].lower()),
    )

    counts_by_category: dict[str, int] = {}
    for e in entries:
        counts_by_category[e["category"]] = counts_by_category.get(e["category"], 0) + 1

    # Priority 30-word audit (explicitly honest!)
    priority_audit = []
    for pw in PRIORITY_WORDS:
        # Handle HI alias -> HELLO
        lookup_key = pw
        entry = entries_by_key.get(lookup_key)
        if not entry and pw == "HI":
            entry = entries_by_key.get("HELLO")
        priority_audit.append(
            {
                "word": pw,
                "live_supported": bool(entry and entry["live_supported"]),
                "model_mode": entry["model_mode"] if (entry and entry["live_supported"]) else None,
                "has_video": bool(entry and entry.get("video_url")),
                "has_image": bool(entry and entry.get("image_url")),
                "in_library": bool(entry),
                "library_id": entry["id"] if entry else None,
                "status": (
                    "live_recognized"
                    if (entry and entry["live_supported"])
                    else ("dictionary_video" if (entry and entry.get("video_url")) else ("dictionary_guide" if entry else "missing"))
                ),
            }
        )

    return {
        "total": len(entries),
        "live_supported_count": sum(1 for e in entries if e["live_supported"]),
        "video_backed_count": sum(1 for e in entries if e.get("video_url")),
        "image_backed_count": sum(1 for e in entries if e.get("image_url")),
        "dictionary_only_count": sum(1 for e in entries if not e["live_supported"]),
        "categories": UNIFIED_CATEGORIES,
        "category_counts": counts_by_category,
        "gestures": entries,
        "priority_audit": priority_audit,
    }
