import React, { useEffect, useState } from 'react';
import { BookOpen, CheckCircle2, Info, ShieldCheck, Users } from 'lucide-react';
import { api } from '../api';

export function AboutPage({ modelInfo }) {
  const [audit, setAudit] = useState(null);

  useEffect(() => {
    api.priorityAudit().then(setAudit).catch(() => {});
  }, []);

  const staticClasses = modelInfo?.static?.classes || [];
  const dynamicClasses = modelInfo?.dynamic?.classes || [];

  return (
    <div className="space-y-6">
      <div className="card-surface p-6">
        <div className="inline-flex items-center gap-1.5 rounded-full bg-indigo-50 px-3 py-1 text-xs font-bold text-indigo-700 ring-1 ring-indigo-200">
          <Info className="h-3.5 w-3.5" />
          About Project &amp; Credits
        </div>
        <h1 className="mt-2 text-2xl font-extrabold text-slate-900 sm:text-3xl">
          Complete Indian Sign Language (ISL) Integrated System
        </h1>
        <p className="mt-2 max-w-3xl text-sm leading-relaxed text-slate-600">
          This capstone application integrates three independently developed student repositories into a single locally runnable laptop application — preserving every working trained model, dataset, dictionary entry, sign video, learning tool, and communication workflow without fabricating data or accuracy.
        </p>
      </div>

      <div className="grid gap-5 md:grid-cols-3">
        <div className="card-surface p-5 space-y-2">
          <div className="flex items-center gap-2 text-sm font-extrabold text-slate-900">
            <ShieldCheck className="h-5 w-5 text-sky-600" />
            Aafia — AI Recognition
          </div>
          <p className="text-xs text-slate-600 leading-relaxed">
            Repo: <code>Aafiashirin/ISL-Recognition-System</code>
          </p>
          <ul className="list-disc pl-4 text-xs text-slate-600 space-y-1">
            <li>2-hand MediaPipe landmark normalization (128-dim)</li>
            <li>Trained Keras MLP A–Z model (93.39% held-out test acc)</li>
            <li>Trained Conv1D+BiGRU dynamic emergency model (98.39% test acc)</li>
            <li>Multi-frame smoothing &amp; low-confidence rejection</li>
          </ul>
        </div>

        <div className="card-surface p-5 space-y-2">
          <div className="flex items-center gap-2 text-sm font-extrabold text-slate-900">
            <BookOpen className="h-5 w-5 text-emerald-600" />
            Ananya — Dictionary &amp; Learning
          </div>
          <p className="text-xs text-slate-600 leading-relaxed">
            Repo: <code>Ananyaa664/ISL-Complete-Project</code>
          </p>
          <ul className="list-disc pl-4 text-xs text-slate-600 space-y-1">
            <li>ISLRTC alphabet (A–Z) &amp; number (0–9) charts + PDFs</li>
            <li>75+ categorized INCLUDE/ISLRTC sign MP4 videos + posters</li>
            <li>Multilingual vocabulary metadata (EN/HI/KN)</li>
            <li>Learning module, quizzes, progress tracking &amp; emergency siren utilities</li>
          </ul>
        </div>

        <div className="card-surface p-5 space-y-2">
          <div className="flex items-center gap-2 text-sm font-extrabold text-slate-900">
            <Users className="h-5 w-5 text-rose-600" />
            Mehek — Communication &amp; Hospital
          </div>
          <p className="text-xs text-slate-600 leading-relaxed">
            Repo: <code>mehekmuskan/ISL</code> (ISL Connect)
          </p>
          <ul className="list-disc pl-4 text-xs text-slate-600 space-y-1">
            <li>Hospital Mode with 115 clinical phrases across 12 wards</li>
            <li>Rapid emergency patient broadcast buttons</li>
            <li>Visual 0–10 Wong-Baker pain scale &amp; body-area selector</li>
            <li>206 speech-to-sign entries &amp; gTTS multilingual MP3 audio</li>
          </ul>
        </div>
      </div>

      {/* Live vs Dictionary-Only Summary */}
      <div className="card-surface p-6 space-y-4">
        <h2 className="text-base font-extrabold text-slate-900">
          Live-Recognizable Classes ({staticClasses.length + dynamicClasses.length} Total)
        </h2>
        <div className="space-y-2 text-xs">
          <div>
            <span className="font-bold text-emerald-700">Static Alphabets ({staticClasses.length}):</span>{' '}
            <span className="font-mono text-slate-700">{staticClasses.join(', ') || 'A–Z'}</span>
          </div>
          <div>
            <span className="font-bold text-emerald-700">Dynamic Emergency Words ({dynamicClasses.length}):</span>{' '}
            <span className="font-mono text-slate-700">{dynamicClasses.join(', ') || 'ACCIDENT, CALL, DOCTOR, HELP, HOT, LOSE, PAIN, THIEF'}</span>
          </div>
        </div>

        {audit && (
          <div className="rounded-xl bg-slate-50 p-4 text-xs text-slate-700 ring-1 ring-slate-200">
            <div className="font-bold text-slate-900 mb-1">30 Priority Words Audit Summary:</div>
            <div className="flex flex-wrap gap-3">
              <span className="inline-flex items-center gap-1 font-semibold text-emerald-700">
                <CheckCircle2 className="h-3.5 w-3.5" />
                Live Model: {audit.live_recognized}
              </span>
              <span className="font-semibold text-sky-700">MP4 Video Reference Only: {audit.dictionary_video}</span>
              <span className="font-semibold text-amber-700">Text Guide Only: {audit.dictionary_guide}</span>
              <span className="font-semibold text-slate-500">Missing: {audit.missing}</span>
            </div>
          </div>
        )}
      </div>

      {/* Upstream Dataset Licenses */}
      <div className="card-surface p-6 space-y-3">
        <h2 className="text-base font-extrabold text-slate-900">Dataset Sources &amp; Licenses</h2>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-100 text-[11px] uppercase text-slate-600">
              <tr>
                <th className="px-3 py-2">Dataset</th>
                <th className="px-3 py-2">License</th>
                <th className="px-3 py-2">Purpose</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              <tr>
                <td className="px-3 py-2 font-semibold">RealSign ISL Alphabet Dataset</td>
                <td className="px-3 py-2">CC0-1.0</td>
                <td className="px-3 py-2">Static A–Z training &amp; reference photos</td>
              </tr>
              <tr>
                <td className="px-3 py-2 font-semibold">Mendeley Emergency ISL Videos (10.17632/2vfdm42337.1)</td>
                <td className="px-3 py-2">CC BY 4.0</td>
                <td className="px-3 py-2">Dynamic 8-class emergency recognition model</td>
              </tr>
              <tr>
                <td className="px-3 py-2 font-semibold">AI4Bharat INCLUDE (Zenodo 4010759)</td>
                <td className="px-3 py-2">CC BY 4.0</td>
                <td className="px-3 py-2">Dictionary &amp; learning MP4 videos</td>
              </tr>
              <tr>
                <td className="px-3 py-2 font-semibold">ISLRTC Official Dictionary &amp; Charts</td>
                <td className="px-3 py-2">Educational attribution</td>
                <td className="px-3 py-2">A–Z / 0–9 charts &amp; reference word videos</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
