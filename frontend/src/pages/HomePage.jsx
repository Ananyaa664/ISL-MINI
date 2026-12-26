import React from 'react';
import {
  Activity,
  ArrowRight,
  BookOpen,
  Camera,
  CheckCircle2,
  GraduationCap,
  HeartPulse,
  MessageSquareText,
  ShieldCheck,
  Sparkles,
  Users,
} from 'lucide-react';

export function HomePage({ onNavigate, modelInfo, apiHealthy, libStats }) {
  const staticAcc = modelInfo?.static?.metrics?.test_accuracy
    ? `${(modelInfo.static.metrics.test_accuracy * 100).toFixed(1)}%`
    : '93.4%*';
  const dynamicAcc = modelInfo?.dynamic?.metrics?.test_accuracy
    ? `${(modelInfo.dynamic.metrics.test_accuracy * 100).toFixed(1)}%`
    : '98.4%*';
  const staticClasses = modelInfo?.static?.classes?.length || 26;
  const dynamicClasses = modelInfo?.dynamic?.classes?.length || 8;

  const cards = [
    {
      id: 'live',
      title: 'Live Recognition',
      desc: 'Real-time 2-hand webcam detection for A–Z alphabets and 8 dynamic emergency words with confidence smoothing & emergency alerts.',
      icon: Camera,
      color: 'from-sky-500 to-blue-600',
      badge: `${staticClasses + dynamicClasses} Live Classes`,
    },
    {
      id: 'dictionary',
      title: 'ISL Dictionary & Library',
      desc: 'Searchable central Gesture Library across 8 categories with images, MP4 videos, EN/HI/KN translations, and camera practice.',
      icon: BookOpen,
      color: 'from-emerald-500 to-teal-600',
      badge: libStats ? `${libStats.total} Entries` : '8 Categories',
    },
    {
      id: 'learning',
      title: 'Learning Centre',
      desc: 'Step-by-step lessons for alphabets, numbers, emergency signs & common words with live webcam matching, quizzes, and mastery tracking.',
      icon: GraduationCap,
      color: 'from-indigo-500 to-violet-600',
      badge: 'Lessons + Quizzes',
    },
    {
      id: 'communication',
      title: 'Communication Hub',
      desc: 'Live Sign→Text sentence builder & TTS, Text/Speech→ISL video gloss player, and Hospital Mode (115 clinical phrases + pain scale).',
      icon: MessageSquareText,
      color: 'from-rose-500 to-orange-500',
      badge: '115 Hospital Phrases',
    },
  ];

  return (
    <div className="space-y-8">
      {/* Hero */}
      <section className="relative overflow-hidden rounded-3xl bg-gradient-to-br from-slate-900 via-sky-900 to-indigo-900 p-8 text-white shadow-xl sm:p-10">
        <div className="absolute -right-16 -top-16 h-64 w-64 rounded-full bg-sky-400/20 blur-3xl" />
        <div className="absolute -bottom-16 -left-16 h-64 w-64 rounded-full bg-indigo-400/20 blur-3xl" />
        <div className="relative z-10 grid gap-8 lg:grid-cols-12 lg:items-center">
          <div className="space-y-4 lg:col-span-7">
            <div className="inline-flex items-center gap-2 rounded-full bg-white/10 px-3.5 py-1 text-xs font-semibold text-sky-100 ring-1 ring-white/20">
              <Sparkles className="h-3.5 w-3.5 text-amber-300" />
              Unified 3-Module Indian Sign Language Platform
            </div>
            <h1 className="text-3xl font-extrabold tracking-tight sm:text-4xl lg:text-5xl">
              Complete Indian Sign Language Recognition, Dictionary, Learning &amp; Communication
            </h1>
            <p className="max-w-2xl text-sm leading-relaxed text-sky-100/90 sm:text-base">
              Combining <strong>Aafia’s</strong> real-time MediaPipe + Keras recognition models,{' '}
              <strong>Ananya’s</strong> verified ISL Dictionary &amp; Learning Centre, and{' '}
              <strong>Mehek’s</strong> Communication &amp; Hospital Connect suite into one cohesive web application.
            </p>
            <div className="flex flex-wrap gap-3 pt-2">
              <button
                onClick={() => onNavigate('live')}
                className="inline-flex items-center gap-2 rounded-xl bg-sky-400 px-5 py-3 text-sm font-bold text-slate-950 shadow-lg transition hover:bg-sky-300"
              >
                <Camera className="h-4 w-4" />
                Start Live Recognition
                <ArrowRight className="h-4 w-4" />
              </button>
              <button
                onClick={() => onNavigate('communication')}
                className="inline-flex items-center gap-2 rounded-xl bg-white/10 px-5 py-3 text-sm font-semibold text-white ring-1 ring-white/25 transition hover:bg-white/20"
              >
                <HeartPulse className="h-4 w-4 text-rose-300" />
                Open Hospital Communication
              </button>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-3 lg:col-span-5">
            <div className="rounded-2xl bg-white/10 p-4 backdrop-blur ring-1 ring-white/15">
              <div className="text-xs font-medium text-sky-200">Alphabet Test Accuracy</div>
              <div className="mt-1 text-2xl font-extrabold text-white">{staticAcc}</div>
              <div className="mt-0.5 text-[11px] text-sky-200/80">26 classes (A–Z) • Keras MLP</div>
            </div>
            <div className="rounded-2xl bg-white/10 p-4 backdrop-blur ring-1 ring-white/15">
              <div className="text-xs font-medium text-sky-200">Emergency Test Accuracy</div>
              <div className="mt-1 text-2xl font-extrabold text-emerald-300">{dynamicAcc}</div>
              <div className="mt-0.5 text-[11px] text-sky-200/80">8 words • Conv1D + BiGRU</div>
            </div>
            <div className="rounded-2xl bg-white/10 p-4 backdrop-blur ring-1 ring-white/15">
              <div className="text-xs font-medium text-sky-200">Central Gesture Library</div>
              <div className="mt-1 text-2xl font-extrabold text-white">
                {libStats?.total ?? '—'}
              </div>
              <div className="mt-0.5 text-[11px] text-sky-200/80">
                {libStats ? `${libStats.video_backed} videos • ${libStats.image_backed} images` : 'Loading library...'}
              </div>
            </div>
            <div className="rounded-2xl bg-white/10 p-4 backdrop-blur ring-1 ring-white/15">
              <div className="text-xs font-medium text-sky-200">Backend AI Engine</div>
              <div className="mt-1 flex items-center gap-1.5 text-lg font-extrabold text-white">
                <span
                  className={`h-2.5 w-2.5 rounded-full ${
                    apiHealthy ? 'bg-emerald-400' : 'bg-rose-400'
                  }`}
                />
                {apiHealthy ? 'Online' : 'Offline'}
              </div>
              <div className="mt-0.5 text-[11px] text-sky-200/80">MediaPipe 2-Hand Tracking</div>
            </div>
          </div>
        </div>
      </section>

      {/* Main Module Cards */}
      <section className="grid gap-5 md:grid-cols-2">
        {cards.map(({ id, title, desc, icon: Icon, color, badge }) => (
          <button
            key={id}
            onClick={() => onNavigate(id)}
            className="card-surface group flex flex-col justify-between p-6 text-left transition hover:-translate-y-0.5 hover:border-sky-300 hover:shadow-md"
          >
            <div>
              <div className="flex items-start justify-between gap-3">
                <div
                  className={`flex h-12 w-12 items-center justify-center rounded-2xl bg-gradient-to-br ${color} text-white shadow-sm`}
                >
                  <Icon className="h-6 w-6" />
                </div>
                <span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-semibold text-slate-700">
                  {badge}
                </span>
              </div>
              <h2 className="mt-4 text-lg font-bold text-slate-900 group-hover:text-sky-700">
                {title}
              </h2>
              <p className="mt-1.5 text-sm leading-relaxed text-slate-600">{desc}</p>
            </div>
            <div className="mt-4 inline-flex items-center gap-1.5 text-xs font-bold text-sky-700">
              Open Module
              <ArrowRight className="h-3.5 w-3.5 transition group-hover:translate-x-1" />
            </div>
          </button>
        ))}
      </section>

      {/* Preserved Team Contributions & Integrity Notice */}
      <section className="grid gap-5 lg:grid-cols-3">
        <div className="card-surface p-5">
          <div className="flex items-center gap-2 text-sm font-bold text-slate-900">
            <ShieldCheck className="h-5 w-5 text-sky-600" />
            Aafia — Recognition Pipeline
          </div>
          <p className="mt-2 text-xs leading-relaxed text-slate-600">
            Preserved trained Keras MLP (A–Z) and Conv1D+BiGRU (8 emergency words) models with exact 128-dim / 256-dim MediaPipe landmark preprocessing, scalers, and multi-frame smoothing.
          </p>
        </div>
        <div className="card-surface p-5">
          <div className="flex items-center gap-2 text-sm font-bold text-slate-900">
            <BookOpen className="h-5 w-5 text-emerald-600" />
            Ananya — Dictionary &amp; Learning
          </div>
          <p className="mt-2 text-xs leading-relaxed text-slate-600">
            Integrated ISLRTC alphabet &amp; number charts, 75+ sign MP4 videos, multilingual vocabulary metadata (EN/HI/KN), step-by-step practice, quizzes, and emergency alert utilities.
          </p>
        </div>
        <div className="card-surface p-5">
          <div className="flex items-center gap-2 text-sm font-bold text-slate-900">
            <Users className="h-5 w-5 text-rose-600" />
            Mehek — Communication &amp; Hospital
          </div>
          <p className="mt-2 text-xs leading-relaxed text-slate-600">
            Integrated ISL Connect Hospital Mode (115 clinical phrases across 12 wards, rapid emergency broadcasts, 0–10 pain scale), 206 speech-to-sign entries, and multilingual TTS.
          </p>
        </div>
      </section>

      {/* Honest Data Integrity Footnote */}
      <section className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-amber-200 bg-amber-50/80 px-5 py-3.5 text-xs text-amber-900">
        <div className="flex items-start gap-2">
          <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-amber-700" />
          <span>
            <strong>Accuracy &amp; Class Honesty:</strong> Reported test accuracies (*) come directly from Aafia’s saved held-out evaluation file (<code className="rounded bg-amber-100 px-1">model_metrics.json</code>). Only the <strong>34 trained classes</strong> (A–Z + 8 emergency words) are marked as live-recognizable.
          </span>
        </div>
        <button
          onClick={() => onNavigate('performance')}
          className="inline-flex items-center gap-1 font-bold text-amber-900 underline hover:text-amber-700"
        >
          <Activity className="h-3.5 w-3.5" />
          View Model Report
        </button>
      </section>
    </div>
  );
}
