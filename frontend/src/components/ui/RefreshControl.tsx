import React, { useEffect, useState } from 'react';
import { RefreshCw, AlertCircle } from 'lucide-react';
import { subscribeAdminEventStatus } from '../../services/adminEvents';

interface Props {
  refreshing: boolean;
  lastUpdated: Date | null;
  onRefresh: () => void;
  error?: string | null;
  /** Auto-refresh interval in seconds (shown in the tooltip). */
  intervalSec?: number;
}

function relative(date: Date | null, now: number): string {
  if (!date) return '—';
  const s = Math.max(0, Math.round((now - date.getTime()) / 1000));
  if (s < 5) return 'just now';
  if (s < 60) return `${s}s ago`;
  const m = Math.round(s / 60);
  return m < 60 ? `${m}m ago` : date.toLocaleTimeString();
}

/** Live indicator + "updated x ago" + Refresh button, shared by all admin pages. */
export const RefreshControl: React.FC<Props> = ({ refreshing, lastUpdated, onRefresh, error, intervalSec }) => {
  const [now, setNow] = useState(Date.now());
  useEffect(() => {
    const t = setInterval(() => setNow(Date.now()), 5000);
    return () => clearInterval(t);
  }, []);

  const [push, setPush] = useState(false);
  useEffect(() => subscribeAdminEventStatus(setPush), []);

  const live = !error;
  return (
    <div className="flex items-center gap-3">
      <div
        className="flex items-center gap-1.5 text-2xs"
        style={{ color: 'var(--text-muted)' }}
        title={intervalSec ? `Auto-refresh every ${intervalSec}s` : undefined}
      >
        {error ? (
          <AlertCircle className="w-3 h-3" style={{ color: 'var(--status-hallucinated)' }} />
        ) : (
          <span
            className={`inline-block w-1.5 h-1.5 rounded-full ${refreshing ? 'animate-pulse' : ''}`}
            style={{ background: 'var(--status-verified)', boxShadow: '0 0 4px var(--status-verified)' }}
          />
        )}
        <span>
          {error ? 'Offline' : push ? 'Live (push)' : live ? 'Live' : ''} · Updated {relative(lastUpdated, now)}
        </span>
      </div>
      <button
        type="button"
        id="admin-refresh-btn"
        onClick={onRefresh}
        disabled={refreshing}
        className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium transition-all"
        style={{
          background: 'var(--admin-accent-bg)',
          border: '1px solid var(--admin-accent-border)',
          color: 'var(--admin-accent-text)',
          opacity: refreshing ? 0.6 : 1,
        }}
      >
        <RefreshCw className={`w-3 h-3 ${refreshing ? 'animate-spin' : ''}`} />
        Refresh
      </button>
    </div>
  );
};
