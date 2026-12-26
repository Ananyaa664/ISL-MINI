import React from 'react';
import { CheckCircle2, AlertCircle, Clock } from 'lucide-react';

export function StatusBadge({ status = 'ok', label, subtle = false }) {
  const styles = {
    ok: 'bg-emerald-50 text-emerald-700 border-emerald-200',
    warn: 'bg-amber-50 text-amber-700 border-amber-200',
    error: 'bg-rose-50 text-rose-700 border-rose-200',
    info: 'bg-sky-50 text-sky-700 border-sky-200',
  };
  const Icon = status === 'ok' ? CheckCircle2 : status === 'error' ? AlertCircle : Clock;
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-medium ${styles[status] || styles.info} ${subtle ? 'opacity-90' : ''}`}
    >
      <Icon className="h-3.5 w-3.5" />
      {label}
    </span>
  );
}
