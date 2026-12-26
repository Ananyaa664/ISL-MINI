import React, { useCallback, useEffect, useRef, useState } from 'react';
import {
  Camera,
  CameraOff,
  Volume2,
  Trash2,
  SlidersHorizontal,
  FlipHorizontal2,
  AlertTriangle,
  Plus,
  Space,
  Delete,
  CheckCircle2,
  Hand,
} from 'lucide-react';
import { api } from '../api';
import { addHistoryEntry } from '../utils/history';
import { getLanguageOptions, getTranslatedText, speakText } from '../utils/speech';

// MediaPipe 21-landmark skeleton connections
const HAND_CONNECTIONS = [
  [0, 1], [1, 2], [2, 3], [3, 4],
  [0, 5], [5, 6], [6, 7], [7, 8],
  [5, 9], [9, 10], [10, 11], [11, 12],
  [9, 13], [13, 14], [14, 15], [15, 16],
  [13, 17], [17, 18], [18, 19], [19, 20],
  [0, 17],
];

const LANG_OPTIONS = getLanguageOptions();

export function LiveRecognitionPage({ modelInfo, initialMode = 'alphabet', onHistoryUpdate, onSendToCommunication }) {
  const videoRef = useRef(null);
  const captureCanvasRef = useRef(null);
  const overlayCanvasRef = useRef(null);
  const streamRef = useRef(null);
  const loopTimerRef = useRef(null);
  const inFlightRef = useRef(false);
  const runningRef = useRef(false);
  const lastStableLabelRef = useRef(null);
  const lastHistoryAtRef = useRef(0);

  const [isRunning, setIsRunning] = useState(false);
  const [starting, setStarting] = useState(false);
  const [cameraError, setCameraError] = useState('');
  const [apiError, setApiError] = useState('');
  const [mode, setMode] = useState(initialMode);
  const [mirrorView, setMirrorView] = useState(true);
  const [confidenceThreshold, setConfidenceThreshold] = useState(0.60);
  const [smoothingWindow, setSmoothingWindow] = useState(6);
  const [selectedLang, setSelectedLang] = useState('en');
  const [autoSpeak, setAutoSpeak] = useState(true);
  const [showSettings, setShowSettings] = useState(false);

  const [result, setResult] = useState(null);
  const [sentence, setSentence] = useState('');
  const [lastRecognized, setLastRecognized] = useState(null);

  const dynamicAvailable = Boolean(modelInfo?.dynamic?.loaded);

  useEffect(() => {
    setMode(initialMode);
  }, [initialMode]);

  const drawOverlay = useCallback((landmarks) => {
    const overlay = overlayCanvasRef.current;
    const video = videoRef.current;
    if (!overlay || !video) return;

    const w = video.videoWidth || 640;
    const h = video.videoHeight || 480;
    if (overlay.width !== w || overlay.height !== h) {
      overlay.width = w;
      overlay.height = h;
    }

    const ctx = overlay.getContext('2d');
    ctx.clearRect(0, 0, w, h);
    if (!landmarks || !landmarks.length) return;

    const colors = ['#0284c7', '#0d9488'];
    landmarks.forEach((hand, hIdx) => {
      const color = colors[hIdx % colors.length];
      ctx.strokeStyle = color;
      ctx.lineWidth = 3;
      ctx.lineCap = 'round';
      HAND_CONNECTIONS.forEach(([a, b]) => {
        const pa = hand[a];
        const pb = hand[b];
        if (!pa || !pb) return;
        ctx.beginPath();
        ctx.moveTo(pa.x * w, pa.y * h);
        ctx.lineTo(pb.x * w, pb.y * h);
        ctx.stroke();
      });

      hand.forEach((pt, idx) => {
        ctx.beginPath();
        ctx.arc(pt.x * w, pt.y * h, idx === 0 ? 6 : 4, 0, Math.PI * 2);
        ctx.fillStyle = idx % 4 === 0 && idx > 0 ? '#f59e0b' : '#ffffff';
        ctx.fill();
        ctx.lineWidth = 2;
        ctx.strokeStyle = color;
        ctx.stroke();
      });
    });
  }, []);

  const stopCamera = useCallback(() => {
    runningRef.current = false;
    setIsRunning(false);
    setStarting(false);
    if (loopTimerRef.current) {
      clearTimeout(loopTimerRef.current);
      loopTimerRef.current = null;
    }
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((t) => t.stop());
      streamRef.current = null;
    }
    if (videoRef.current) {
      videoRef.current.srcObject = null;
    }
    drawOverlay([]);
  }, [drawOverlay]);

  useEffect(() => {
    return () => {
      stopCamera();
    };
  }, [stopCamera]);

  const sendFrame = useCallback(async () => {
    if (!runningRef.current) return;
    const video = videoRef.current;
    const cap = captureCanvasRef.current;

    if (!video || !cap || video.readyState < 2 || inFlightRef.current) {
      loopTimerRef.current = setTimeout(sendFrame, 120);
      return;
    }

    inFlightRef.current = true;
    try {
      const targetW = 480;
      const aspect = video.videoHeight && video.videoWidth ? video.videoHeight / video.videoWidth : 0.75;
      const targetH = Math.round(targetW * aspect);
      cap.width = targetW;
      cap.height = targetH;

      const ctx = cap.getContext('2d');
      ctx.save();
      if (mirrorView) {
        ctx.translate(targetW, 0);
        ctx.scale(-1, 1);
      }
      ctx.drawImage(video, 0, 0, targetW, targetH);
      ctx.restore();

      const dataUrl = cap.toDataURL('image/jpeg', 0.72);
      const data = await api.predict({
        image: dataUrl,
        mode,
        confidence_threshold: confidenceThreshold,
        smoothing_window: smoothingWindow,
        stability_required: Math.max(2, Math.min(4, Math.floor(smoothingWindow / 2))),
        mirror: false, // already mirrored on capture canvas if enabled
      });

      if (!runningRef.current) return;
      setApiError('');
      setResult(data);
      drawOverlay(data.landmarks || []);

      if (data.recognized && data.label) {
        setLastRecognized(data);
        const now = Date.now();
        const isNewLabel = data.label !== lastStableLabelRef.current;
        const cooldownPassed = now - lastHistoryAtRef.current > 2800;

        if (isNewLabel || cooldownPassed) {
          lastStableLabelRef.current = data.label;
          lastHistoryAtRef.current = now;

          const updated = addHistoryEntry({
            label: data.label,
            displayText: data.display_text || data.label,
            confidence: data.confidence,
            mode,
            category: data.metadata?.category || (mode === 'emergency' ? 'Emergency' : 'Alphabet'),
          });
          if (onHistoryUpdate) onHistoryUpdate(updated);

          if (autoSpeak && isNewLabel) {
            const spoken = getTranslatedText(data.display_text || data.label, data.metadata, selectedLang);
            speakText(spoken, selectedLang);
          }
        }
      } else if (data.status === 'no_hand') {
        lastStableLabelRef.current = null;
      }
    } catch (err) {
      setApiError(err.message || 'Failed to communicate with recognition API.');
    } finally {
      inFlightRef.current = false;
      if (runningRef.current) {
        const delay = mode === 'emergency' ? 90 : 140;
        loopTimerRef.current = setTimeout(sendFrame, delay);
      }
    }
  }, [autoSpeak, confidenceThreshold, drawOverlay, mirrorView, mode, onHistoryUpdate, selectedLang, smoothingWindow]);

  const startCamera = async () => {
    setCameraError('');
    setApiError('');
    setStarting(true);

    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      setCameraError('Webcam API is not supported in this browser or context. Open this site over HTTPS (or localhost) in Chrome, Edge, or Firefox.');
      setStarting(false);
      return;
    }

    try {
      await api.reset().catch(() => {});
      const stream = await navigator.mediaDevices.getUserMedia({
        video: {
          width: { ideal: 640 },
          height: { ideal: 480 },
          facingMode: 'user',
        },
        audio: false,
      });
      streamRef.current = stream;
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
        await videoRef.current.play();
      }
      runningRef.current = true;
      setIsRunning(true);
      setStarting(false);
      lastStableLabelRef.current = null;
      sendFrame();
    } catch (err) {
      if (err.name === 'NotAllowedError' || err.name === 'PermissionDeniedError') {
        setCameraError('Camera permission denied. Please allow webcam access in your browser address bar and try again.');
      } else if (err.name === 'NotFoundError') {
        setCameraError('No webcam device detected. Please connect a camera and retry.');
      } else {
        setCameraError(`Unable to access camera: ${err.message || err.name}`);
      }
      setStarting(false);
    }
  };

  // Reset backend buffer when switching mode
  const handleModeChange = async (newMode) => {
    setMode(newMode);
    setResult(null);
    lastStableLabelRef.current = null;
    await api.reset().catch(() => {});
  };

  const handleClear = async () => {
    setResult(null);
    setLastRecognized(null);
    lastStableLabelRef.current = null;
    await api.reset().catch(() => {});
  };

  const handleAppendToSentence = () => {
    const active = result?.recognized ? result : lastRecognized;
    if (!active?.label) return;
    const token = mode === 'alphabet' ? active.label : `${active.display_text || active.label} `;
    setSentence((prev) => prev + token);
  };

  const displayOutput = (() => {
    if (!isRunning && !lastRecognized) {
      return { text: 'Ready to Recognise', sub: 'Click Start Recognition to begin', status: 'idle' };
    }
    if (!result) {
      return { text: 'Detecting...', sub: 'Waiting for first camera frame', status: 'idle' };
    }
    if (result.recognized) {
      return {
        text: getTranslatedText(result.display_text || result.label, result.metadata, selectedLang),
        english: result.display_text || result.label,
        sub: result.metadata?.meaning || 'Recognised sign',
        status: 'recognized',
      };
    }
    if (result.status === 'collecting') {
      return {
        text: result.display_text,
        sub: 'Keep performing the emergency gesture steadily',
        status: 'collecting',
      };
    }
    if (result.status === 'no_hand') {
      return {
        text: 'SHOW HAND(S) TO CAMERA',
        sub: 'No hand landmarks currently detected',
        status: 'no_hand',
      };
    }
    return {
      text: 'UNKNOWN / SIGN NOT RECOGNISED',
      sub: `Confidence below ${(confidenceThreshold * 100).toFixed(0)}% threshold or stabilizing`,
      status: 'unknown',
    };
  })();

  const confPct = result?.confidence ? Math.round(result.confidence * 100) : 0;

  return (
    <div className="space-y-6">
      {/* Header & Controls Bar */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 sm:text-3xl">Live Sign Recognition</h1>
          <p className="text-sm text-slate-500">
            Real-time webcam detection powered by MediaPipe 2-hand landmarks and trained AI models
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <div className="inline-flex rounded-xl border border-sky-200 bg-white p-1 shadow-sm">
            <button
              onClick={() => handleModeChange('alphabet')}
              className={`rounded-lg px-3.5 py-1.5 text-sm font-semibold transition ${
                mode === 'alphabet' ? 'bg-sky-600 text-white shadow-sm' : 'text-slate-600 hover:bg-sky-50'
              }`}
            >
              Alphabet A–Z
            </button>
            <button
              onClick={() => handleModeChange('emergency')}
              disabled={!dynamicAvailable}
              title={dynamicAvailable ? 'Dynamic emergency gesture recognition' : 'Emergency dynamic model not loaded'}
              className={`rounded-lg px-3.5 py-1.5 text-sm font-semibold transition ${
                mode === 'emergency' ? 'bg-sky-600 text-white shadow-sm' : 'text-slate-600 hover:bg-sky-50'
              } disabled:opacity-40 disabled:cursor-not-allowed`}
            >
              Emergency Words
            </button>
          </div>

          <button
            onClick={() => setShowSettings((v) => !v)}
            className="btn-secondary py-2"
            title="Stability Settings"
          >
            <SlidersHorizontal className="h-4 w-4" />
            Controls
          </button>
        </div>
      </div>

      {/* Collapsible Threshold & Smoothing Settings */}
      {showSettings && (
        <div className="card-surface grid gap-5 p-5 sm:grid-cols-3 bg-sky-50/40">
          <div>
            <label className="flex items-center justify-between text-xs font-semibold text-slate-700 mb-1.5">
              <span>Confidence Threshold</span>
              <span className="text-sky-700">{Math.round(confidenceThreshold * 100)}%</span>
            </label>
            <input
              type="range"
              min="0.30"
              max="0.90"
              step="0.05"
              value={confidenceThreshold}
              onChange={(e) => setConfidenceThreshold(Number(e.target.value))}
              className="w-full accent-sky-600"
            />
            <p className="mt-1 text-[11px] text-slate-500">
              Results below this show UNKNOWN to prevent false predictions.
            </p>
          </div>

          <div>
            <label className="flex items-center justify-between text-xs font-semibold text-slate-700 mb-1.5">
              <span>Multi-Frame Smoothing Window</span>
              <span className="text-sky-700">{smoothingWindow} frames</span>
            </label>
            <input
              type="range"
              min="1"
              max="12"
              step="1"
              value={smoothingWindow}
              onChange={(e) => setSmoothingWindow(Number(e.target.value))}
              className="w-full accent-sky-600"
            />
            <p className="mt-1 text-[11px] text-slate-500">
              Higher values reduce flickering between rapid frames.
            </p>
          </div>

          <div className="flex flex-col justify-center gap-2.5">
            <label className="inline-flex items-center gap-2 text-xs font-semibold text-slate-700 cursor-pointer">
              <input
                type="checkbox"
                checked={autoSpeak}
                onChange={(e) => setAutoSpeak(e.target.checked)}
                className="h-4 w-4 rounded border-sky-300 text-sky-600 focus:ring-sky-500"
              />
              Auto-speak newly recognised signs
            </label>
            <label className="inline-flex items-center gap-2 text-xs font-semibold text-slate-700 cursor-pointer">
              <input
                type="checkbox"
                checked={mirrorView}
                onChange={(e) => setMirrorView(e.target.checked)}
                className="h-4 w-4 rounded border-sky-300 text-sky-600 focus:ring-sky-500"
              />
              Mirror webcam horizontally
            </label>
          </div>
        </div>
      )}

      {/* Alerts */}
      {cameraError && (
        <div className="flex items-start gap-3 rounded-2xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-800">
          <AlertTriangle className="h-5 w-5 shrink-0 mt-0.5 text-rose-600" />
          <div>{cameraError}</div>
        </div>
      )}
      {apiError && (
        <div className="flex items-start gap-3 rounded-2xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-800">
          <AlertTriangle className="h-5 w-5 shrink-0 mt-0.5 text-amber-600" />
          <div>API Warning: {apiError}</div>
        </div>
      )}

      {/* Main Split Grid */}
      <div className="grid gap-6 lg:grid-cols-12">
        {/* Left: Webcam Feed + Overlay */}
        <div className="lg:col-span-7 space-y-4">
          <div className="card-surface overflow-hidden">
            <div className="relative aspect-[4/3] w-full bg-slate-900">
              <video
                ref={videoRef}
                autoPlay
                playsInline
                muted
                className={`h-full w-full object-cover ${mirrorView ? '-scale-x-100' : ''}`}
              />
              <canvas
                ref={overlayCanvasRef}
                className="pointer-events-none absolute inset-0 h-full w-full object-cover"
              />
              <canvas ref={captureCanvasRef} className="hidden" />

              {!isRunning && (
                <div className="absolute inset-0 flex flex-col items-center justify-center bg-gradient-to-b from-slate-900/75 to-sky-950/85 p-6 text-center text-white">
                  <div className="mb-4 flex h-16 w-16 items-center justify-center rounded-2xl bg-sky-500/20 border border-sky-400/40">
                    <Camera className="h-8 w-8 text-sky-300" />
                  </div>
                  <h3 className="text-xl font-bold">Camera Preview Off</h3>
                  <p className="mt-1 max-w-sm text-sm text-sky-100/80">
                    Click Start Recognition below to enable your webcam and begin continuous sign detection.
                  </p>
                  <button
                    onClick={startCamera}
                    disabled={starting}
                    className="btn-primary mt-5 px-6 py-3 text-base shadow-lg"
                  >
                    <Camera className="h-5 w-5" />
                    {starting ? 'Requesting Camera...' : 'Start Recognition'}
                  </button>
                </div>
              )}

              {/* Live telemetry overlay badges */}
              {isRunning && (
                <div className="absolute left-3 top-3 right-3 flex items-center justify-between gap-2">
                  <div className="inline-flex items-center gap-2 rounded-full bg-slate-900/75 px-3 py-1 text-xs font-semibold text-white backdrop-blur">
                    <span className="h-2 w-2 rounded-full bg-emerald-400 animate-pulse" />
                    LIVE • {mode === 'alphabet' ? 'A–Z' : 'EMERGENCY'}
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="inline-flex items-center gap-1 rounded-full bg-slate-900/75 px-2.5 py-1 text-xs font-medium text-sky-200 backdrop-blur">
                      <Hand className="h-3.5 w-3.5" />
                      {result?.hand_count || 0} hand{result?.hand_count === 1 ? '' : 's'}
                    </span>
                    {result?.latency_ms != null && (
                      <span className="rounded-full bg-slate-900/75 px-2.5 py-1 text-xs font-medium text-slate-200 backdrop-blur">
                        {result.latency_ms} ms
                      </span>
                    )}
                  </div>
                </div>
              )}

              {/* Sequence progress bar for dynamic emergency mode */}
              {isRunning && mode === 'emergency' && result?.sequence_progress != null && (
                <div className="absolute bottom-0 left-0 right-0 bg-slate-900/60 px-4 py-2 backdrop-blur-sm">
                  <div className="flex items-center justify-between text-[11px] font-medium text-sky-100 mb-1">
                    <span>Temporal Frame Buffer</span>
                    <span>{Math.round(result.sequence_progress * 100)}%</span>
                  </div>
                  <div className="h-1.5 w-full overflow-hidden rounded-full bg-white/20">
                    <div
                      className="h-full rounded-full bg-sky-400 transition-all duration-150"
                      style={{ width: `${Math.round(result.sequence_progress * 100)}%` }}
                    />
                  </div>
                </div>
              )}
            </div>

            {/* Camera action toolbar */}
            <div className="flex flex-wrap items-center justify-between gap-2 border-t border-sky-100 bg-white px-4 py-3">
              <div className="flex flex-wrap gap-2">
                {!isRunning ? (
                  <button onClick={startCamera} disabled={starting} className="btn-primary">
                    <Camera className="h-4 w-4" />
                    {starting ? 'Starting...' : 'Start Recognition'}
                  </button>
                ) : (
                  <button
                    onClick={stopCamera}
                    className="inline-flex items-center gap-2 rounded-xl bg-rose-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-rose-700"
                  >
                    <CameraOff className="h-4 w-4" />
                    Stop Camera
                  </button>
                )}

                <button onClick={() => setMirrorView((v) => !v)} className="btn-secondary">
                  <FlipHorizontal2 className="h-4 w-4" />
                  Flip
                </button>
              </div>

              <button onClick={handleClear} className="btn-secondary text-slate-600 border-slate-200">
                <Trash2 className="h-4 w-4" />
                Clear Result
              </button>
            </div>
          </div>
        </div>

        {/* Right: Prediction Display + Audio + Sentence Builder */}
        <div className="lg:col-span-5 space-y-4">
          {/* Primary Prediction Card */}
          <div className="card-surface p-6">
            <div className="flex items-center justify-between mb-3">
              <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                Recognised Output
              </span>
              <select
                value={selectedLang}
                onChange={(e) => setSelectedLang(e.target.value)}
                className="rounded-lg border border-sky-200 bg-sky-50 px-2.5 py-1 text-xs font-semibold text-sky-800 focus:outline-none focus:ring-2 focus:ring-sky-400"
              >
                {LANG_OPTIONS.map((l) => (
                  <option key={l.code} value={l.code}>
                    {l.label}
                  </option>
                ))}
              </select>
            </div>

            <div
              className={`rounded-2xl border p-6 text-center transition ${
                displayOutput.status === 'recognized'
                  ? 'border-emerald-200 bg-emerald-50/70'
                  : displayOutput.status === 'unknown'
                  ? 'border-amber-200 bg-amber-50/70'
                  : 'border-sky-100 bg-sky-50/60'
              }`}
            >
              <div
                className={`font-extrabold tracking-tight break-words ${
                  displayOutput.status === 'recognized'
                    ? 'text-5xl text-emerald-700'
                    : displayOutput.status === 'unknown'
                    ? 'text-xl text-amber-800'
                    : 'text-2xl text-slate-700'
                }`}
              >
                {displayOutput.text}
              </div>

              {displayOutput.english && selectedLang !== 'en' && (
                <div className="mt-1 text-sm font-semibold text-slate-600">
                  English: {displayOutput.english}
                </div>
              )}

              <p className="mt-2 text-xs text-slate-600">{displayOutput.sub}</p>

              {/* Confidence Meter */}
              <div className="mt-5 text-left">
                <div className="flex items-center justify-between text-xs font-semibold mb-1">
                  <span className="text-slate-600">Confidence</span>
                  <span
                    className={
                      confPct >= confidenceThreshold * 100 ? 'text-emerald-700' : 'text-amber-700'
                    }
                  >
                    {confPct}%
                  </span>
                </div>
                <div className="h-3 w-full overflow-hidden rounded-full bg-white border border-slate-200">
                  <div
                    className={`h-full rounded-full transition-all duration-200 ${
                      displayOutput.status === 'recognized'
                        ? 'bg-emerald-500'
                        : confPct > 0
                        ? 'bg-amber-400'
                        : 'bg-slate-200'
                    }`}
                    style={{ width: `${Math.min(100, confPct)}%` }}
                  />
                </div>
              </div>
            </div>

            {/* Speech & Quick Actions */}
            <div className="mt-4 flex flex-wrap gap-2">
              <button
                onClick={() => {
                  const target = result?.recognized ? result : lastRecognized;
                  if (target) {
                    speakText(
                      getTranslatedText(target.display_text || target.label, target.metadata, selectedLang),
                      selectedLang
                    );
                  }
                }}
                disabled={!result?.recognized && !lastRecognized}
                className="btn-primary flex-1"
              >
                <Volume2 className="h-4 w-4" />
                Speak Audio
              </button>
              <button
                onClick={handleAppendToSentence}
                disabled={!result?.recognized && !lastRecognized}
                className="btn-secondary flex-1"
              >
                <Plus className="h-4 w-4" />
                Add to Text
              </button>
            </div>

            {/* Top-3 Model Candidates */}
            {result?.top_predictions?.length > 0 && (
              <div className="mt-5 border-t border-slate-100 pt-4">
                <div className="text-xs font-semibold text-slate-500 mb-2">
                  Top Model Predictions
                </div>
                <div className="space-y-2">
                  {result.top_predictions.map((p) => (
                    <div key={p.label} className="flex items-center gap-3 text-xs">
                      <span className="w-20 font-bold text-slate-800 truncate">{p.label}</span>
                      <div className="h-2 flex-1 overflow-hidden rounded-full bg-slate-100">
                        <div
                          className="h-full rounded-full bg-sky-500 transition-all"
                          style={{ width: `${Math.round(p.confidence * 100)}%` }}
                        />
                      </div>
                      <span className="w-11 text-right font-medium text-slate-600">
                        {(p.confidence * 100).toFixed(1)}%
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* Sentence Builder Card */}
          <div className="card-surface p-5 space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                Sentence Builder
              </span>
              {lastRecognized?.recognized && (
                <span className="inline-flex items-center gap-1 text-[11px] font-medium text-emerald-700">
                  <CheckCircle2 className="h-3.5 w-3.5" />
                  Last: {lastRecognized.display_text || lastRecognized.label}
                </span>
              )}
            </div>

            <div className="min-h-[60px] rounded-xl border border-sky-100 bg-sky-50/50 px-3.5 py-2.5 text-lg font-semibold text-slate-900 break-words">
              {sentence || <span className="text-sm font-normal text-slate-400">Add recognised signs to form a word or phrase...</span>}
            </div>

            <div className="flex flex-wrap gap-2">
              <button
                onClick={() => setSentence((s) => s + ' ')}
                className="btn-secondary py-1.5 text-xs"
              >
                <Space className="h-3.5 w-3.5" />
                Space
              </button>
              <button
                onClick={() => setSentence((s) => s.slice(0, -1))}
                className="btn-secondary py-1.5 text-xs"
              >
                <Delete className="h-3.5 w-3.5" />
                Backspace
              </button>
              <button
                onClick={() => sentence.trim() && speakText(sentence, selectedLang)}
                disabled={!sentence.trim()}
                className="btn-primary py-1.5 text-xs"
              >
                <Volume2 className="h-3.5 w-3.5" />
                Speak Sentence
              </button>
              <button
                onClick={() => setSentence('')}
                disabled={!sentence}
                className="btn-secondary py-1.5 text-xs text-rose-600 border-rose-200 hover:bg-rose-50"
              >
                Clear
              </button>
              {onSendToCommunication && (
                <button
                  onClick={() => onSendToCommunication(sentence || (lastRecognized?.display_text || lastRecognized?.label || ''))}
                  disabled={!sentence.trim() && !lastRecognized}
                  className="btn-primary py-1.5 text-xs bg-indigo-600 hover:bg-indigo-700"
                >
                  Send to Communication →
                </button>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
