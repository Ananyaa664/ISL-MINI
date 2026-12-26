# Unified ISL System — Dataset Sources, Licenses & Attributions

This integrated application preserves and credits all three team repositories and their upstream open Indian Sign Language datasets.

## Team Repository Contributions
1. **Aafia (`Aafiashirin/ISL-Recognition-System`)**
   - Real-time 2-hand MediaPipe landmark extraction & normalization (128-dim)
   - Trained static A–Z alphabet model (`static_isl_model.keras`, Keras MLP) + scaler & labels
   - Trained dynamic emergency words model (`dynamic_isl_model.keras`, Conv1D+BiGRU, 30×256-dim) + scaler & labels
   - RealSign & Mendeley reference images, evaluation metrics, FastAPI & React recognition UI
2. **Ananya (`Ananyaa664/ISL-Complete-Project`)**
   - ISL Dictionary catalog, multilingual `isl_vocabulary.json` (EN/HI/KN + articulation guides)
   - ISLRTC alphabet chart PNGs (`A–Z`), ISLRTC number chart PNGs (`0–9`), reference PDFs
   - 15 standalone word MP4 videos + 75 categorized ISL sign MP4 videos & poster JPGs
   - Learning Centre logic (practice feedback, mastery tracking, quizzes)
   - Emergency alert detector (`emergencyDetector.js`) & Web Audio siren (`emergencySiren.js`)
   - Merged `communicate-engine` (speech recognition, TTS, text-to-ISL gloss concepts)
3. **Mehek (`mehekmuskan/ISL` — ISL Connect)**
   - Hospital Communication Mode (`hospital_phrases.json`: 115 clinical phrases across 12 wards, EN/HI/KN, urgency tags, ISL sequences)
   - Speech-to-Sign Vocabulary (`speech_to_sign_vocab.json`: 206 entries across 10 categories)
   - Visual 0–10 Wong-Baker pain scale, body-area selector, rapid emergency patient broadcast concepts
   - Optional gTTS multilingual MP3 audio synthesis

## Upstream Datasets & Licenses
| Dataset | Source | License | Usage |
|---|---|---|---|
| **RealSign ISL Alphabet Dataset** | https://github.com/RealSign62/RealSign-Indian-Sign-Language-Dataset | CC0-1.0 (Public Domain) | A–Z static model training & reference images (4 signers) |
| **Emergency ISL Hand Gesture Video Dataset** (Adithya V. & Rajesh R.) | https://data.mendeley.com/datasets/2vfdm42337/1 (`10.17632/2vfdm42337.1`) | CC BY 4.0 | Dynamic emergency model (8 classes: `ACCIDENT`, `CALL`, `DOCTOR`, `HELP`, `HOT`, `LOSE`, `PAIN`, `THIEF`) |
| **AI4Bharat INCLUDE** | https://zenodo.org/records/4010759 | CC BY 4.0 | Dictionary & Learning reference MP4 videos |
| **ISLRTC Official Dictionary & Charts** | https://www.islrtc.nic.in/ | Educational non-commercial attribution | Alphabet (A–Z) & Number (0–9) charts, reference videos |
| **CISLR / BridgeConn ISL Dictionary** | https://huggingface.co/datasets/Exploration-Lab/CISLR | AFL-3.0 / CC BY-SA 4.0 | Word video references (dictionary only, not live model classes) |

> **Academic Integrity Notice:** Only the **34 classes** trained inside Aafia's verified Keras models (A–Z alphabets + 8 emergency words) are marked as `Live Recognition Supported`. All other entries in the Gesture Library are explicitly tagged as dictionary video/image/text references.
