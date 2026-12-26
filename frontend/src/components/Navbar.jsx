import React, { useState } from 'react';
import {
  Activity,
  BookOpen,
  Camera,
  GraduationCap,
  Hand,
  History,
  Home,
  Info,
  Menu,
  MessageSquareText,
  X,
} from 'lucide-react';

const NAV_ITEMS = [
  { id: 'home', label: 'Home', icon: Home },
  { id: 'live', label: 'Live Recognition', icon: Camera },
  { id: 'dictionary', label: 'ISL Dictionary', icon: BookOpen },
  { id: 'learning', label: 'Learning Centre', icon: GraduationCap },
  { id: 'communication', label: 'Communication', icon: MessageSquareText },
  { id: 'history', label: 'History', icon: History },
  { id: 'performance', label: 'Model Performance', icon: Activity },
  { id: 'about', label: 'About', icon: Info },
];

export function Navbar({ activePage, onNavigate, apiHealthy, sentenceCount = 0 }) {
  const [mobileOpen, setMobileOpen] = useState(false);

  const go = (id) => {
    onNavigate(id);
    setMobileOpen(false);
  };

  return (
    <header className="sticky top-0 z-40 border-b border-sky-100 bg-white/95 backdrop-blur">
      <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-4 sm:px-6 lg:px-8">
        <button
          onClick={() => go('home')}
          className="flex items-center gap-2.5 text-left focus:outline-none"
        >
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-sky-500 to-indigo-600 text-white shadow-sm">
            <Hand className="h-5 w-5" />
          </div>
          <div className="leading-tight">
            <div className="text-sm font-extrabold tracking-tight text-slate-900">
              ISL Connect Studio
            </div>
            <div className="text-[11px] font-medium text-sky-700">
              Recognition • Dictionary • Learning • Communication
            </div>
          </div>
        </button>

        <nav className="hidden items-center gap-1 xl:flex">
          {NAV_ITEMS.map(({ id, label, icon: Icon }) => {
            const active = activePage === id;
            return (
              <button
                key={id}
                onClick={() => go(id)}
                className={`relative flex items-center gap-1.5 rounded-xl px-2.5 py-2 text-xs font-semibold transition ${
                  active
                    ? 'bg-sky-50 text-sky-700 ring-1 ring-sky-200'
                    : 'text-slate-600 hover:bg-slate-50 hover:text-slate-900'
                }`}
              >
                <Icon className="h-3.5 w-3.5" />
                {label}
                {id === 'communication' && sentenceCount > 0 && (
                  <span className="ml-0.5 rounded-full bg-indigo-600 px-1.5 py-0.2 text-[10px] font-bold text-white">
                    {sentenceCount}
                  </span>
                )}
              </button>
            );
          })}
        </nav>

        <div className="flex items-center gap-2">
          <div
            className={`hidden items-center gap-1.5 rounded-full px-3 py-1 text-[11px] font-semibold sm:flex ${
              apiHealthy
                ? 'bg-emerald-50 text-emerald-700 ring-1 ring-emerald-200'
                : 'bg-rose-50 text-rose-700 ring-1 ring-rose-200'
            }`}
          >
            <span
              className={`h-2 w-2 rounded-full ${
                apiHealthy ? 'bg-emerald-500 animate-pulse' : 'bg-rose-500'
              }`}
            />
            {apiHealthy ? 'AI Ready' : 'API Offline'}
          </div>

          <button
            onClick={() => setMobileOpen((v) => !v)}
            className="rounded-lg p-2 text-slate-600 hover:bg-slate-100 xl:hidden"
            aria-label="Toggle Menu"
          >
            {mobileOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
          </button>
        </div>
      </div>

      {mobileOpen && (
        <div className="border-t border-sky-100 bg-white px-4 py-3 xl:hidden">
          <div className="grid grid-cols-2 gap-1.5 sm:grid-cols-4">
            {NAV_ITEMS.map(({ id, label, icon: Icon }) => {
              const active = activePage === id;
              return (
                <button
                  key={id}
                  onClick={() => go(id)}
                  className={`flex items-center gap-2 rounded-xl px-3 py-2 text-xs font-semibold ${
                    active ? 'bg-sky-50 text-sky-700 ring-1 ring-sky-200' : 'text-slate-600 hover:bg-slate-50'
                  }`}
                >
                  <Icon className="h-4 w-4" />
                  {label}
                </button>
              );
            })}
          </div>
        </div>
      )}
    </header>
  );
}
