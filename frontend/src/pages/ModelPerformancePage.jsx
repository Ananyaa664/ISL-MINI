import React, { useEffect, useState } from 'react';
import { Activity, AlertCircle, CheckCircle2, Cpu, Database, ShieldCheck } from 'lucide-react';
import { api } from '../api';

export function ModelPerformancePage() {
  const [diag, setDiag] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    api
      .diagnostics()
      .then(setDiag)
      .catch((err) => setError(err.message || 'Failed to load diagnostics.'))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="card-surface p-10 text-center text-sm text-slate-500">
        Loading model metrics &amp; diagnostics...
      </div>
    );
  }
  if (error) {
    return (
      <div className="rounded-2xl border border-rose-200 bg-rose-50 p-5 text-sm text-rose-700">
        {error}
      </div>
    );
  }

  const staticModel = diag?.models?.static || {};
  const dynamicModel = diag?.models?.dynamic || {};
  const sMetrics = staticModel.metrics || {};
  const dMetrics = dynamicModel.metrics || {};
  const libCounts = diag?.dataset?.library_counts || {};

  const pct = (v) => (typeof v === 'number' ? `${(v * 100).toFixed(2)}%` : '—');

  return (
    <div className="space-y-6">
      <div className="card-surface p-6">
        <div className="inline-flex items-center gap-1.5 rounded-full bg-sky-50 px-3 py-1 text-xs font-bold text-sky-700 ring-1 ring-sky-200">
          <Activity className="h-3.5 w-3.5" />
          Verified Evaluation &amp; System Diagnostics
        </div>
        <h1 className="mt-2 text-2xl font-extrabold text-slate-900 sm:text-3xl">
          Model Performance &amp; Honesty Report
        </h1>
        <p className="mt-1 text-sm text-slate-600">
          Displays the actual saved held-out evaluation metrics from Aafia’s preserved trained models alongside live runtime health. Offline test accuracy, live webcam confidence, and user-tested accuracy are intentionally kept separate.
        </p>

        {/* System Health Row */}
        <div className="mt-5 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          <div className="rounded-xl bg-slate-50 p-4 ring-1 ring-slate-200">
            <div className="flex items-center gap-2 text-xs font-bold text-slate-600">
              <CheckCircle2 className="h-4 w-4 text-emerald-600" />
              Backend API
            </div>
            <div className="mt-1 text-sm font-extrabold text-slate-900">
              {diag?.api?.status === 'ok' ? 'Healthy' : 'Error'}
            </div>
          </div>
          <div className="rounded-xl bg-slate-50 p-4 ring-1 ring-slate-200">
            <div className="flex items-center gap-2 text-xs font-bold text-slate-600">
              <Cpu className="h-4 w-4 text-sky-600" />
              MediaPipe Hands
            </div>
            <div className="mt-1 text-sm font-extrabold text-slate-900">
              {diag?.mediapipe?.status === 'ok' ? 'Ready (2-Hand)' : 'Unavailable'}
            </div>
          </div>
          <div className="rounded-xl bg-slate-50 p-4 ring-1 ring-slate-200">
            <div className="flex items-center gap-2 text-xs font-bold text-slate-600">
              <ShieldCheck className="h-4 w-4 text-emerald-600" />
              Static A–Z Model
            </div>
            <div className="mt-1 text-sm font-extrabold text-slate-900">
              {staticModel.loaded ? `Loaded (${staticModel.num_classes} classes)` : 'Not Loaded'}
            </div>
          </div>
          <div className="rounded-xl bg-slate-50 p-4 ring-1 ring-slate-200">
            <div className="flex items-center gap-2 text-xs font-bold text-slate-600">
              <Database className="h-4 w-4 text-indigo-600" />
              Dynamic Model
            </div>
            <div className="mt-1 text-sm font-extrabold text-slate-900">
              {dynamicModel.loaded ? `Loaded (${dynamicModel.num_classes} classes)` : 'Not Loaded'}
            </div>
          </div>
        </div>
      </div>

      {/* Accuracy Distinction Notice */}
      <div className="rounded-2xl border border-amber-200 bg-amber-50 p-4 text-xs text-amber-900">
        <div className="flex items-start gap-2">
          <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-amber-700" />
          <div>
            <strong>Important Metric Distinction:</strong>
            <ul className="mt-1 list-disc space-y-0.5 pl-4">
              <li>
                <strong>Offline Test Accuracy</strong> (below): Measured on held-out test splits inside Aafia’s training pipeline (<code>models/model_metrics.json</code>).
              </li>
              <li>
                <strong>Live Webcam Confidence</strong>: Per-frame softmax probability shown during real-time inference — NOT overall model accuracy.
              </li>
              <li>
                <strong>Real-World User Accuracy</strong>: Depends on lighting, webcam angle, background, and regional ISL variation.
              </li>
            </ul>
          </div>
        </div>
      </div>

      {/* Two Model Cards */}
      <div className="grid gap-6 lg:grid-cols-2">
        {/* Static Model */}
        <div className="card-surface space-y-4 p-6">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-extrabold text-slate-900">Static Alphabet Model (A–Z)</h2>
            <span className="rounded-full bg-emerald-50 px-3 py-1 text-xs font-bold text-emerald-700 ring-1 ring-emerald-200">
              {pct(sMetrics.test_accuracy)} Test Acc
            </span>
          </div>
          <div className="grid grid-cols-2 gap-3 text-xs sm:grid-cols-3">
            <div className="rounded-xl bg-slate-50 p-3">
              <div className="text-slate-500">Architecture</div>
              <div className="font-bold text-slate-900">Keras MLP</div>
            </div>
            <div className="rounded-xl bg-slate-50 p-3">
              <div className="text-slate-500">Input Features</div>
              <div className="font-bold text-slate-900">128-dim (2-hand)</div>
            </div>
            <div className="rounded-xl bg-slate-50 p-3">
              <div className="text-slate-500">Macro F1</div>
              <div className="font-bold text-slate-900">{pct(sMetrics.test_macro_f1)}</div>
            </div>
            <div className="rounded-xl bg-slate-50 p-3">
              <div className="text-slate-500">Val Accuracy</div>
              <div className="font-bold text-slate-900">{pct(sMetrics.val_accuracy)}</div>
            </div>
            <div className="rounded-xl bg-slate-50 p-3">
              <div className="text-slate-500">Test Samples</div>
              <div className="font-bold text-slate-900">{sMetrics.test_samples ?? '—'}</div>
            </div>
            <div className="rounded-xl bg-slate-50 p-3">
              <div className="text-slate-500">Dataset</div>
              <div className="font-bold text-slate-900">RealSign (CC0)</div>
            </div>
          </div>

          {sMetrics.per_class && (
            <div className="max-h-72 overflow-y-auto rounded-xl border border-slate-200">
              <table className="w-full text-left text-xs">
                <thead className="sticky top-0 bg-slate-100 text-[11px] uppercase text-slate-600">
                  <tr>
                    <th className="px-3 py-2">Class</th>
                    <th className="px-3 py-2">Precision</th>
                    <th className="px-3 py-2">Recall</th>
                    <th className="px-3 py-2">F1</th>
                    <th className="px-3 py-2">Support</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {Object.entries(sMetrics.per_class).map(([cls, row]) => (
                    <tr key={cls} className="hover:bg-sky-50/40">
                      <td className="px-3 py-1.5 font-extrabold text-slate-900">{cls}</td>
                      <td className="px-3 py-1.5">{pct(row.precision)}</td>
                      <td className="px-3 py-1.5">{pct(row.recall)}</td>
                      <td className="px-3 py-1.5 font-semibold">{pct(row.f1)}</td>
                      <td className="px-3 py-1.5 text-slate-500">{row.support}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>

        {/* Dynamic Model */}
        <div className="card-surface space-y-4 p-6">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-extrabold text-slate-900">Dynamic Emergency Model (8 Words)</h2>
            <span className="rounded-full bg-emerald-50 px-3 py-1 text-xs font-bold text-emerald-700 ring-1 ring-emerald-200">
              {pct(dMetrics.test_accuracy)} Test Acc
            </span>
          </div>
          <div className="grid grid-cols-2 gap-3 text-xs sm:grid-cols-3">
            <div className="rounded-xl bg-slate-50 p-3">
              <div className="text-slate-500">Architecture</div>
              <div className="font-bold text-slate-900">Conv1D + BiGRU</div>
            </div>
            <div className="rounded-xl bg-slate-50 p-3">
              <div className="text-slate-500">Input Sequence</div>
              <div className="font-bold text-slate-900">30 × 256-dim</div>
            </div>
            <div className="rounded-xl bg-slate-50 p-3">
              <div className="text-slate-500">Macro F1</div>
              <div className="font-bold text-slate-900">{pct(dMetrics.test_macro_f1)}</div>
            </div>
            <div className="rounded-xl bg-slate-50 p-3">
              <div className="text-slate-500">Val Accuracy</div>
              <div className="font-bold text-slate-900">{pct(dMetrics.val_accuracy)}</div>
            </div>
            <div className="rounded-xl bg-slate-50 p-3">
              <div className="text-slate-500">Test Samples</div>
              <div className="font-bold text-slate-900">{dMetrics.test_samples ?? '—'}</div>
            </div>
            <div className="rounded-xl bg-slate-50 p-3">
              <div className="text-slate-500">Dataset</div>
              <div className="font-bold text-slate-900">Mendeley (CC BY)</div>
            </div>
          </div>

          {dMetrics.per_class && (
            <div className="overflow-hidden rounded-xl border border-slate-200">
              <table className="w-full text-left text-xs">
                <thead className="bg-slate-100 text-[11px] uppercase text-slate-600">
                  <tr>
                    <th className="px-3 py-2">Class</th>
                    <th className="px-3 py-2">Precision</th>
                    <th className="px-3 py-2">Recall</th>
                    <th className="px-3 py-2">F1</th>
                    <th className="px-3 py-2">Support</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {Object.entries(dMetrics.per_class).map(([cls, row]) => (
                    <tr key={cls} className="hover:bg-sky-50/40">
                      <td className="px-3 py-2 font-extrabold text-slate-900">{cls}</td>
                      <td className="px-3 py-2">{pct(row.precision)}</td>
                      <td className="px-3 py-2">{pct(row.recall)}</td>
                      <td className="px-3 py-2 font-semibold">{pct(row.f1)}</td>
                      <td className="px-3 py-2 text-slate-500">{row.support}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          <div className="rounded-xl bg-slate-50 p-4 text-xs text-slate-600">
            <div className="font-bold text-slate-800">Unified Library Snapshot</div>
            <div className="mt-1">
              Total Entries: <strong>{libCounts.total}</strong> • Live Model Classes:{' '}
              <strong>{libCounts.live_supported}</strong> • MP4 Videos:{' '}
              <strong>{libCounts.video_backed}</strong> • Images:{' '}
              <strong>{libCounts.image_backed}</strong> • Hospital Phrases:{' '}
              <strong>{libCounts.hospital_phrases}</strong>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
