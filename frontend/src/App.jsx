import React, { useEffect, useState } from 'react';
import { Navbar } from './components/Navbar';
import { HomePage } from './pages/HomePage';
import { LiveRecognitionPage } from './pages/LiveRecognitionPage';
import { DictionaryPage } from './pages/DictionaryPage';
import { LearningCentrePage } from './pages/LearningCentrePage';
import { CommunicationPage } from './pages/CommunicationPage';
import { HistoryPage } from './pages/HistoryPage';
import { ModelPerformancePage } from './pages/ModelPerformancePage';
import { AboutPage } from './pages/AboutPage';
import { api } from './api';
import { loadHistory } from './utils/history';

export default function App() {
  const [activePage, setActivePage] = useState('home');
  const [liveInitialMode, setLiveInitialMode] = useState('alphabet');
  const [practiceGesture, setPracticeGesture] = useState(null);
  const [apiHealthy, setApiHealthy] = useState(false);
  const [modelInfo, setModelInfo] = useState(null);
  const [libStats, setLibStats] = useState(null);
  const [history, setHistory] = useState(() => loadHistory());
  const [sharedSentence, setSharedSentence] = useState('');

  useEffect(() => {
    let mounted = true;
    const check = async () => {
      try {
        const [h, m, lib] = await Promise.all([api.health(), api.modelInfo(), api.library()]);
        if (!mounted) return;
        setApiHealthy(h.status === 'ok');
        setModelInfo(m);
        setLibStats({
          total: lib.total_all,
          live_supported: lib.live_supported_count,
          video_backed: lib.video_backed_count,
          image_backed: lib.image_backed_count,
        });
      } catch {
        if (!mounted) return;
        setApiHealthy(false);
      }
    };
    check();
    const timer = setInterval(check, 25000);
    return () => {
      mounted = false;
      clearInterval(timer);
    };
  }, []);

  const navigate = (page) => {
    setActivePage(page);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handlePracticeGesture = (gesture) => {
    setPracticeGesture(gesture);
    navigate('learning');
  };

  const handleSendToCommunication = (text) => {
    if (text?.trim()) {
      setSharedSentence(text.trim());
    }
    navigate('communication');
  };

  const sentenceWords = sharedSentence.trim() ? sharedSentence.trim().split(/\s+/).length : 0;

  return (
    <div className="flex min-h-screen flex-col">
      <Navbar
        activePage={activePage}
        onNavigate={navigate}
        apiHealthy={apiHealthy}
        sentenceCount={sentenceWords}
      />

      <main className="mx-auto w-full max-w-7xl flex-1 px-4 py-8 sm:px-6 lg:px-8">
        {activePage === 'home' && (
          <HomePage
            onNavigate={navigate}
            modelInfo={modelInfo}
            apiHealthy={apiHealthy}
            libStats={libStats}
          />
        )}
        {activePage === 'live' && (
          <LiveRecognitionPage
            modelInfo={modelInfo}
            initialMode={liveInitialMode}
            onHistoryUpdate={setHistory}
            onSendToCommunication={handleSendToCommunication}
          />
        )}
        {activePage === 'dictionary' && (
          <DictionaryPage onPracticeGesture={handlePracticeGesture} />
        )}
        {activePage === 'learning' && (
          <LearningCentrePage
            initialPracticeGesture={practiceGesture}
            onClearInitialPractice={() => setPracticeGesture(null)}
          />
        )}
        {activePage === 'communication' && (
          <CommunicationPage
            sharedSentence={sharedSentence}
            onSharedSentenceChange={setSharedSentence}
            onNavigate={navigate}
          />
        )}
        {activePage === 'history' && (
          <HistoryPage entries={history} onHistoryChange={setHistory} />
        )}
        {activePage === 'performance' && <ModelPerformancePage />}
        {activePage === 'about' && <AboutPage modelInfo={modelInfo} />}
      </main>

      <footer className="border-t border-sky-100 bg-white/80 py-5 text-center text-xs text-slate-500">
        <div className="mx-auto max-w-7xl px-4">
          ISL Connect Studio • Integrated Academic Project (Aafia • Ananya • Mehek) • MediaPipe, TensorFlow/Keras, FastAPI &amp; React
        </div>
      </footer>
    </div>
  );
}
