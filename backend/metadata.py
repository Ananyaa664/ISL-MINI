"""
Gesture metadata, descriptions, categories, and multilingual translations
(English, Hindi, Kannada, Malayalam) for verified ISL classes.

Only gestures whose meanings are verified are included here.
Translations preserve exact meaning without alteration.
"""

from __future__ import annotations

ALPHABET_EXPLANATIONS: dict[str, str] = {
    "A": "Two-handed ISL fingerspelling for the letter A: form the A hand shape with both hands meeting near the fingertips/thumbs.",
    "B": "Two-handed ISL fingerspelling for the letter B: bring both hands together forming twin closed loops representing the rounded strokes of B.",
    "C": "ISL fingerspelling for the letter C: curve the fingers and thumb into a clear semi-circular C shape facing outward.",
    "D": "Two-handed ISL fingerspelling for the letter D: hold one index finger vertical as the stem and curve the other hand against it to form D.",
    "E": "Two-handed ISL fingerspelling for the letter E: extend one index finger onto the palm/fingertip of the opposite hand to outline E.",
    "F": "Two-handed ISL fingerspelling for the letter F: cross the index and middle fingers of one hand over the opposite index finger.",
    "G": "Two-handed ISL fingerspelling for the letter G: stack both closed fists vertically with thumbs/index sides aligned.",
    "H": "Two-handed ISL fingerspelling for the letter H: place one open flat hand horizontally across/over the other open palm.",
    "I": "ISL fingerspelling for the letter I: extend the index or pinky finger straight upward with the remaining fingers folded cleanly.",
    "J": "ISL fingerspelling for the letter J: use the extended finger to depict the hooked shape of the letter J.",
    "K": "Two-handed ISL fingerspelling for the letter K: hold one index finger straight and hook the opposite bent index finger against its side.",
    "L": "ISL fingerspelling for the letter L: extend the thumb and index finger at a right angle forming an L shape.",
    "M": "Two-handed ISL fingerspelling for the letter M: lay three extended fingers across the open palm of the opposite hand.",
    "N": "Two-handed ISL fingerspelling for the letter N: lay two extended fingers (index and middle) across the open opposite palm.",
    "O": "ISL fingerspelling for the letter O: curve the thumb and index finger together into a clean circular ring.",
    "P": "Two-handed ISL fingerspelling for the letter P: hold one index finger upright and touch the curved thumb-index ring of the other hand to its top.",
    "Q": "Two-handed ISL fingerspelling for the letter Q: form a circle with one hand and touch its base with the opposite index finger for the tail.",
    "R": "Two-handed ISL fingerspelling for the letter R: rest a curved index finger against the open flat palm of the opposite hand.",
    "S": "Two-handed ISL fingerspelling for the letter S: hook or interlock the two pinky fingers to represent the S shape.",
    "T": "Two-handed ISL fingerspelling for the letter T: touch the tip of one upright index finger beneath the horizontal opposite index finger.",
    "U": "ISL fingerspelling for the letter U: hold the thumb and index finger (or cupped hand) upward forming an open U curve.",
    "V": "ISL fingerspelling for the letter V: spread the index and middle fingers upward in a clear V shape.",
    "W": "Two-handed ISL fingerspelling for the letter W: interlock all fingers of both hands tilted upward to create the W silhouette.",
    "X": "Two-handed ISL fingerspelling for the letter X: cross the two extended index fingers directly over each other.",
    "Y": "Two-handed ISL fingerspelling for the letter Y: rest the side of one index finger against the spread thumb-index fork of the other hand.",
    "Z": "Two-handed ISL fingerspelling for the letter Z: tilt both angled palms/fingers near each other to indicate the Z contour.",
}

# Verified Emergency ISL word gestures from Mendeley dataset (DOI: 10.17632/2vfdm42337.1)
EMERGENCY_METADATA: dict[str, dict] = {
    "ACCIDENT": {
        "display_name": "Accident",
        "meaning": "Accident / Collision",
        "category": "Emergency",
        "gesture_type": "dynamic",
        "explanation": "Dynamic ISL emergency gesture representing a collision/accident — both hands move quickly toward each other and collide.",
        "translations": {
            "en": "Accident",
            "hi": "दुर्घटना",
            "kn": "ಅಪಘಾತ",
            "ml": "അപകടം",
        },
    },
    "CALL": {
        "display_name": "Call",
        "meaning": "Make a phone call",
        "category": "Emergency",
        "gesture_type": "dynamic",
        "explanation": "Dynamic ISL emergency gesture representing calling for assistance — form a phone hand shape near the ear/cheek.",
        "translations": {
            "en": "Call",
            "hi": "कॉल करें",
            "kn": "ಕರೆ ಮಾಡಿ",
            "ml": "വിളിക്കുക",
        },
    },
    "DOCTOR": {
        "display_name": "Doctor",
        "meaning": "Doctor / Medical professional",
        "category": "Emergency",
        "gesture_type": "static",
        "explanation": "ISL emergency gesture for Doctor — tap or hold the fingertips on the opposite wrist (checking the pulse).",
        "translations": {
            "en": "Doctor",
            "hi": "डॉक्टर",
            "kn": "ವೈದ್ಯರು",
            "ml": "ഡോക്ടർ",
        },
    },
    "HELP": {
        "display_name": "Help",
        "meaning": "Need help / Assistance",
        "category": "Emergency",
        "gesture_type": "dynamic",
        "explanation": "Dynamic ISL emergency gesture requesting immediate help — closed hand resting on the open opposite palm lifting upward.",
        "translations": {
            "en": "Help",
            "hi": "मदद",
            "kn": "ಸಹಾಯ",
            "ml": "സഹായം",
        },
    },
    "HOT": {
        "display_name": "Hot",
        "meaning": "Hot / High temperature / Burn warning",
        "category": "Emergency",
        "gesture_type": "dynamic",
        "explanation": "Dynamic ISL emergency gesture indicating heat or fever — curved hand moving outward away from the mouth or face.",
        "translations": {
            "en": "Hot",
            "hi": "गर्म",
            "kn": "ಬಿಸಿ",
            "ml": "ചൂട്",
        },
    },
    "LOSE": {
        "display_name": "Lose",
        "meaning": "Lost / Missing something or someone",
        "category": "Emergency",
        "gesture_type": "dynamic",
        "explanation": "Dynamic ISL emergency gesture indicating losing something or being lost — open hands parting downward.",
        "translations": {
            "en": "Lose",
            "hi": "खो गया",
            "kn": "ಕಳೆದುಹೋಗಿದೆ",
            "ml": "നഷ്ടപ്പെട്ടു",
        },
    },
    "PAIN": {
        "display_name": "Pain",
        "meaning": "Pain / Physical discomfort",
        "category": "Emergency",
        "gesture_type": "dynamic",
        "explanation": "Dynamic ISL emergency gesture communicating pain — pointing/moving both index fingers toward each other repeatedly.",
        "translations": {
            "en": "Pain",
            "hi": "दर्द",
            "kn": "ನೋವು",
            "ml": "വേദന",
        },
    },
    "THIEF": {
        "display_name": "Thief",
        "meaning": "Thief / Theft alert",
        "category": "Emergency",
        "gesture_type": "dynamic",
        "explanation": "Dynamic ISL emergency gesture alerting about theft/a thief — sweeping or grabbing hand motion across the body.",
        "translations": {
            "en": "Thief",
            "hi": "चोर",
            "kn": "ಕಳ್ಳ",
            "ml": "കള്ളൻ",
        },
    },
}

# Language codes for Web Speech API (browser TTS)
SUPPORTED_LANGUAGES = {
    "en": {"label": "English", "speech_lang": "en-IN", "fallback_lang": "en-US"},
    "hi": {"label": "हिन्दी (Hindi)", "speech_lang": "hi-IN", "fallback_lang": "hi-IN"},
    "kn": {"label": "ಕನ್ನಡ (Kannada)", "speech_lang": "kn-IN", "fallback_lang": "kn-IN"},
    "ml": {"label": "മലയാളം (Malayalam)", "speech_lang": "ml-IN", "fallback_lang": "ml-IN"},
}


def get_gesture_metadata(label: str) -> dict:
    """Return verified metadata for any alphabet or emergency gesture label."""
    norm = label.strip().upper()
    if len(norm) == 1 and "A" <= norm <= "Z":
        return {
            "label": norm,
            "display_name": f"Letter {norm}",
            "meaning": f"English Alphabet '{norm}' (ISL Fingerspelling)",
            "category": "Alphabet",
            "gesture_type": "static",
            "explanation": ALPHABET_EXPLANATIONS.get(
                norm, f"Indian Sign Language fingerspelling gesture for letter {norm}."
            ),
            "translations": {
                "en": norm,
                "hi": f"अक्षर {norm}",
                "kn": f"ಅಕ್ಷರ {norm}",
                "ml": f"അക്ഷരം {norm}",
            },
        }

    if norm in EMERGENCY_METADATA:
        meta = dict(EMERGENCY_METADATA[norm])
        meta["label"] = norm
        return meta

    return {
        "label": norm,
        "display_name": norm.title(),
        "meaning": norm.title(),
        "category": "Common Words",
        "gesture_type": "dynamic",
        "explanation": f"Indian Sign Language gesture for {norm.title()}.",
        "translations": {
            "en": norm.title(),
            "hi": norm.title(),
            "kn": norm.title(),
            "ml": norm.title(),
        },
    }
