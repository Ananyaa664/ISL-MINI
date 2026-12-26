// Browser Web Speech API helper supporting English, Hindi, Kannada, and Malayalam.

const LANG_CONFIG = {
  en: { label: 'English', lang: 'en-IN', fallback: 'en-US' },
  hi: { label: 'हिन्दी (Hindi)', lang: 'hi-IN', fallback: 'hi-IN' },
  kn: { label: 'ಕನ್ನಡ (Kannada)', lang: 'kn-IN', fallback: 'kn-IN' },
  ml: { label: 'മലയാളം (Malayalam)', lang: 'ml-IN', fallback: 'ml-IN' },
};

export function getLanguageOptions() {
  return Object.entries(LANG_CONFIG).map(([code, meta]) => ({
    code,
    ...meta,
  }));
}

export function isSpeechSupported() {
  return typeof window !== 'undefined' && 'speechSynthesis' in window;
}

export function speakText(text, langCode = 'en', rate = 0.95) {
  if (!isSpeechSupported() || !text) return false;
  try {
    window.speechSynthesis.cancel();
    const cfg = LANG_CONFIG[langCode] || LANG_CONFIG.en;
    const utterance = new SpeechSynthesisUtterance(String(text));
    utterance.rate = rate;
    utterance.pitch = 1.0;

    const voices = window.speechSynthesis.getVoices() || [];
    const exactVoice = voices.find((v) => v.lang && v.lang.toLowerCase() === cfg.lang.toLowerCase());
    const prefix = langCode.toLowerCase();
    const prefixVoice = voices.find((v) => v.lang && v.lang.toLowerCase().startsWith(prefix));
    const fallbackVoice = voices.find((v) => v.lang && v.lang.toLowerCase() === cfg.fallback.toLowerCase());

    const chosen = exactVoice || prefixVoice || fallbackVoice;
    if (chosen) {
      utterance.voice = chosen;
      utterance.lang = chosen.lang;
    } else {
      utterance.lang = cfg.lang;
    }

    window.speechSynthesis.speak(utterance);
    return true;
  } catch {
    return false;
  }
}

export function getTranslatedText(label, metadata, langCode = 'en') {
  if (!metadata || !metadata.translations) return label || '';
  return metadata.translations[langCode] || metadata.translations.en || label || '';
}
