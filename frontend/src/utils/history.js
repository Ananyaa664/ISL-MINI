const STORAGE_KEY = 'isl_recognition_history_v1';
const MAX_ENTRIES = 200;

export function loadHistory() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return [];
    const parsed = JSON.parse(raw);
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

export function addHistoryEntry({ label, displayText, confidence, mode, category }) {
  const existing = loadHistory();
  const entry = {
    id: `${Date.now()}-${Math.random().toString(36).slice(2, 7)}`,
    label,
    displayText: displayText || label,
    confidence: Number(confidence) || 0,
    mode: mode || 'alphabet',
    category: category || (mode === 'emergency' ? 'Emergency' : 'Alphabet'),
    timestamp: new Date().toISOString(),
  };
  const updated = [entry, ...existing].slice(0, MAX_ENTRIES);
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(updated));
  } catch {
    // ignore storage quota errors
  }
  return updated;
}

export function clearHistory() {
  try {
    localStorage.removeItem(STORAGE_KEY);
  } catch {
    // ignore
  }
  return [];
}

export function exportHistoryCsv(entries) {
  const header = ['Timestamp', 'Gesture', 'Category', 'Mode', 'Confidence (%)'];
  const rows = entries.map((e) => [
    new Date(e.timestamp).toLocaleString(),
    `"${String(e.displayText || e.label).replace(/"/g, '""')}"`,
    e.category,
    e.mode,
    (e.confidence * 100).toFixed(1),
  ]);
  const csv = [header.join(','), ...rows.map((r) => r.join(','))].join('\n');
  const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = `isl_recognition_history_${new Date().toISOString().slice(0, 10)}.csv`;
  a.click();
  URL.revokeObjectURL(url);
}
