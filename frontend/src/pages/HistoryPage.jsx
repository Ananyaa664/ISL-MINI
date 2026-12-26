import React from 'react';
import { Trash2, Download, Volume2, Clock } from 'lucide-react';
import { clearHistory, exportHistoryCsv } from '../utils/history';
import { speakText } from '../utils/speech';

export function HistoryPage({ entries, onHistoryChange }) {
  const handleClear = () => {
    const empty = clearHistory();
    onHistoryChange(empty);
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 sm:text-3xl">Recognition History</h1>
          <p className="text-sm text-slate-500">
            Locally stored log of previously recognised ISL signs with timestamps and confidence scores.
          </p>
        </div>

        <div className="flex flex-wrap gap-2">
          <button
            onClick={() => exportHistoryCsv(entries)}
            disabled={entries.length === 0}
            className="btn-secondary"
          >
            <Download className="h-4 w-4" />
            Export CSV
          </button>
          <button
            onClick={handleClear}
            disabled={entries.length === 0}
            className="inline-flex items-center gap-2 rounded-xl border border-rose-200 bg-rose-50 px-4 py-2.5 text-sm font-semibold text-rose-700 transition hover:bg-rose-100 disabled:opacity-50"
          >
            <Trash2 className="h-4 w-4" />
            Clear History
          </button>
        </div>
      </div>

      {entries.length === 0 ? (
        <div className="card-surface flex flex-col items-center justify-center p-14 text-center">
          <div className="mb-3 flex h-14 w-14 items-center justify-center rounded-2xl bg-sky-100 text-sky-600">
            <Clock className="h-7 w-7" />
          </div>
          <h3 className="text-lg font-bold text-slate-900">No history recorded yet</h3>
          <p className="mt-1 max-w-sm text-sm text-slate-500">
            Recognised gestures from the Live Recognition page will automatically appear here.
          </p>
        </div>
      ) : (
        <div className="card-surface overflow-hidden">
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-sky-100 text-sm">
              <thead className="bg-sky-50/70">
                <tr>
                  <th className="px-5 py-3.5 text-left text-xs font-semibold uppercase tracking-wider text-slate-600">
                    Gesture
                  </th>
                  <th className="px-5 py-3.5 text-left text-xs font-semibold uppercase tracking-wider text-slate-600">
                    Category
                  </th>
                  <th className="px-5 py-3.5 text-left text-xs font-semibold uppercase tracking-wider text-slate-600">
                    Confidence
                  </th>
                  <th className="px-5 py-3.5 text-left text-xs font-semibold uppercase tracking-wider text-slate-600">
                    Date &amp; Time
                  </th>
                  <th className="px-5 py-3.5 text-right text-xs font-semibold uppercase tracking-wider text-slate-600">
                    Audio
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 bg-white">
                {entries.map((entry) => (
                  <tr key={entry.id} className="hover:bg-sky-50/40 transition">
                    <td className="px-5 py-3.5 font-bold text-slate-900 text-base">
                      {entry.displayText || entry.label}
                    </td>
                    <td className="px-5 py-3.5">
                      <span className="rounded-full bg-sky-100 px-2.5 py-0.5 text-xs font-semibold text-sky-800">
                        {entry.category}
                      </span>
                    </td>
                    <td className="px-5 py-3.5">
                      <div className="flex items-center gap-2">
                        <div className="h-2 w-20 overflow-hidden rounded-full bg-slate-100">
                          <div
                            className="h-full rounded-full bg-emerald-500"
                            style={{ width: `${Math.round(entry.confidence * 100)}%` }}
                          />
                        </div>
                        <span className="font-semibold text-slate-700">
                          {(entry.confidence * 100).toFixed(1)}%
                        </span>
                      </div>
                    </td>
                    <td className="px-5 py-3.5 text-slate-500 text-xs">
                      {new Date(entry.timestamp).toLocaleString()}
                    </td>
                    <td className="px-5 py-3.5 text-right">
                      <button
                        onClick={() => speakText(entry.displayText || entry.label, 'en')}
                        className="inline-flex items-center justify-center rounded-lg p-2 text-sky-600 hover:bg-sky-100"
                        title="Replay speech"
                      >
                        <Volume2 className="h-4 w-4" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
