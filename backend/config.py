"""Central configuration for the Unified Indian Sign Language (ISL) Application."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data"
LIBRARY_DIR = DATA_DIR / "library"
ALPHABET_DIR = LIBRARY_DIR / "alphabet"
ALPHABET_ISLRTC_DIR = LIBRARY_DIR / "alphabet_islrtc"
NUMBERS_DIR = LIBRARY_DIR / "numbers"
EMERGENCY_DIR = LIBRARY_DIR / "emergency"
WORD_VIDEOS_DIR = LIBRARY_DIR / "word_videos"
SIGNS_DIR = DATA_DIR / "signs"
METADATA_DIR = DATA_DIR / "metadata"
PROCESSED_DIR = DATA_DIR / "processed"
DOCS_DIR = PROJECT_ROOT / "docs"

MANIFEST_FILE = DATA_DIR / "dataset_manifest.json"
ATTRIBUTIONS_FILE = METADATA_DIR / "ATTRIBUTIONS.md"
ISL_VOCAB_FILE = METADATA_DIR / "isl_vocabulary.json"
SIGNS_MANIFEST_FILE = SIGNS_DIR / "manifest.json"
HOSPITAL_PHRASES_FILE = METADATA_DIR / "hospital_phrases.json"
SPEECH_TO_SIGN_FILE = METADATA_DIR / "speech_to_sign_vocab.json"

MODELS_DIR = PROJECT_ROOT / "models"
STATIC_MODEL_PATH = MODELS_DIR / "static_isl_model.keras"
STATIC_SKLEARN_FALLBACK_PATH = MODELS_DIR / "static_isl_model.joblib"
STATIC_SCALER_PATH = MODELS_DIR / "static_scaler.joblib"
STATIC_LABELS_PATH = MODELS_DIR / "static_labels.json"

DYNAMIC_MODEL_PATH = MODELS_DIR / "dynamic_isl_model.keras"
DYNAMIC_SKLEARN_FALLBACK_PATH = MODELS_DIR / "dynamic_isl_model.joblib"
DYNAMIC_SCALER_PATH = MODELS_DIR / "dynamic_scaler.joblib"
DYNAMIC_LABELS_PATH = MODELS_DIR / "dynamic_labels.json"

METRICS_PATH = MODELS_DIR / "model_metrics.json"
EVAL_RESULTS_PATH = MODELS_DIR / "live_verification_results.json"

FRONTEND_DIST_DIR = PROJECT_ROOT / "frontend" / "dist"

# Feature extraction configuration (EXACT match with Aafia's trained models)
# 2 hands x 21 landmarks x 3 coords (x, y, z) + 2 presence flags = 128 features
NUM_HANDS = 2
NUM_LANDMARKS = 21
COORDS_PER_LANDMARK = 3
HAND_FEATURE_DIM = NUM_HANDS * NUM_LANDMARKS * COORDS_PER_LANDMARK + NUM_HANDS  # 128

# Dynamic gesture sequence configuration (EXACT match with Aafia's Conv1D+BiGRU model)
SEQUENCE_LENGTH = 30  # frames per dynamic gesture sequence

# Live recognition stability defaults (configurable from UI/API)
DEFAULT_CONFIDENCE_THRESHOLD = 0.60
DEFAULT_DYNAMIC_CONFIDENCE_THRESHOLD = 0.65
DEFAULT_SMOOTHING_WINDOW = 6
DEFAULT_STABILITY_REQUIRED = 3

LOW_CONFIDENCE_MESSAGE = "Sign Not Recognized. Please Try Again."

# Priority vocabulary list explicitly requested for audit & display
PRIORITY_WORDS = [
    "HELP",
    "DOCTOR",
    "PLEASE",
    "THIEF",
    "CALL",
    "ACCIDENT",
    "HOT",
    "PAIN",
    "HELLO",
    "HI",
    "THANK YOU",
    "SORRY",
    "YES",
    "NO",
    "COME",
    "GO",
    "STOP",
    "WATER",
    "FOOD",
    "HOME",
    "HOSPITAL",
    "POLICE",
    "DANGER",
    "EMERGENCY",
    "MEDICINE",
    "WHERE",
    "WAIT",
    "NEED",
    "GOOD",
    "BAD",
]

# Ensure core directories exist at import time
for _d in (DATA_DIR, LIBRARY_DIR, METADATA_DIR, PROCESSED_DIR, MODELS_DIR):
    _d.mkdir(parents=True, exist_ok=True)
