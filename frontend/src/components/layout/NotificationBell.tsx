import React, { useState, useEffect, useCallback, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { Bell, CheckCircle2, AlertCircle, CheckCheck, FileText } from 'lucide-react';
import { api } from '../../services/api';
import { NotificationItem } from '../../types';
import { useLanguage } from '../../contexts/LanguageContext';

interface NotificationBellProps {
  placement?: 'sidebar' | 'topbar';
}

export const NotificationBell: React.FC<NotificationBellProps> = ({ placement = 'sidebar' }) => {
  const [open, setOpen] = useState(false);
  const [items, setItems] = useState<NotificationItem[]>([]);
  const [unreadCount, setUnreadCount] = useState(0);
  const [loading, setLoading] = useState(false);
  const containerRef = useRef<HTMLDivElement>(null);
  const navigate = useNavigate();
  const { lang, t } = useLanguage();

  const formatRelativeTime = (iso: string): string => {
    const ts = Date.parse(iso);
    if (Number.isNaN(ts)) return '';
    const diffSec = Math.max(0, Math.floor((Date.now() - ts) / 1000));
    if (diffSec < 60) return t('common.justNow');
    if (diffSec < 3600) return t('common.minutesAgo', { n: Math.floor(diffSec / 60) });
    if (diffSec < 86400) return t('common.hoursAgo', { n: Math.floor(diffSec / 3600) });
    return new Date(ts).toLocaleDateString(lang === 'vi' ? 'vi-VN' : 'en-US', { month: 'short', day: 'numeric' });
  };

  const fetchNotifications = useCallback(async (showSpinner = false) => {
    if (showSpinner) setLoading(true);
    try {
      const data = await api.getNotifications(false, 20);
      setItems(data.items || []);
      setUnreadCount(data.unreadCount || 0);
    } catch {
      // Keep previous list on transient network error
    } finally {
      if (showSpinner) setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchNotifications(false);
    const interval = setInterval(() => fetchNotifications(false), 30000);
    const onFocus = () => fetchNotifications(false);
    const onRefresh = () => fetchNotifications(false);
    window.addEventListener('focus', onFocus);
    window.addEventListener('vericite:notifications-refresh', onRefresh);
    return () => {
      clearInterval(interval);
      window.removeEventListener('focus', onFocus);
      window.removeEventListener('vericite:notifications-refresh', onRefresh);
    };
  }, [fetchNotifications]);

  useEffect(() => {
    if (!open) return;
    fetchNotifications(items.length === 0);
    const handleOutside = (e: MouseEvent) => {
      if (containerRef.current && !containerRef.current.contains(e.target as Node)) {
        setOpen(false);
      }
    };
    const handleEscape = (e: KeyboardEvent) => {
      if (e.key === 'Escape') setOpen(false);
    };
    document.addEventListener('mousedown', handleOutside);
    document.addEventListener('keydown', handleEscape);
    return () => {
      document.removeEventListener('mousedown', handleOutside);
      document.removeEventListener('keydown', handleEscape);
    };
  }, [open, fetchNotifications, items.length]);

  const handleMarkAllRead = async () => {
    try {
      const res = await api.markNotificationsRead();
      setUnreadCount(res.unreadCount);
      setItems((prev) => prev.map((n) => ({ ...n, isRead: true })));
    } catch {
      // ignore
    }
  };

  const handleItemClick = async (item: NotificationItem) => {
    if (!item.isRead) {
      try {
        const res = await api.markNotificationsRead([item.id]);
        setUnreadCount(res.unreadCount);
        setItems((prev) =>
          prev.map((n) => (n.id === item.id ? { ...n, isRead: true } : n)),
        );
      } catch {
        // ignore
      }
    }
    setOpen(false);
    if (item.documentId) {
      navigate(`/reports/${item.documentId}`);
    }
  };

  const popoverPositionClass =
    placement === 'sidebar'
      ? 'fixed top-12 left-4 md:left-60 w-80 max-w-[calc(100vw-2rem)]'
      : 'absolute right-0 top-10 w-80 max-w-[calc(100vw-2rem)]';

  return (
    <div ref={containerRef} className="relative">
      <button
        type="button"
        id={`notification-bell-${placement}`}
        onClick={() => setOpen((v) => !v)}
        className="relative p-1.5 rounded-md transition-colors"
        style={{
          color: open ? 'var(--text-primary)' : 'var(--text-muted)',
          background: open ? 'rgba(128,128,128,0.1)' : 'transparent',
        }}
        aria-label={t('notif.title')}
        title={t('notif.title')}
      >
        <Bell className="w-4 h-4" />
        {unreadCount > 0 && (
          <span
            className="absolute -top-0.5 -right-0.5 min-w-[16px] h-4 px-1 rounded-full flex items-center justify-center text-[10px] font-semibold leading-none"
            style={{
              background: '#ef4444',
              color: '#ffffff',
            }}
          >
            {unreadCount > 9 ? '9+' : unreadCount}
          </span>
        )}
      </button>

      {open && (
        <div
          className={`${popoverPositionClass} z-50 rounded-xl shadow-2xl overflow-hidden animate-fade-in`}
          style={{
            background: 'var(--bg-card)',
            border: '1px solid var(--border-default)',
          }}
        >
          {/* Header */}
          <div
            className="px-3.5 py-2.5 flex items-center justify-between"
            style={{ borderBottom: '1px solid var(--border-subtle)' }}
          >
            <div className="flex items-center gap-2">
              <span className="text-xs font-semibold" style={{ color: 'var(--text-primary)' }}>
                {t('notif.title')}
              </span>
              {unreadCount > 0 && (
                <span
                  className="text-2xs px-1.5 py-0.5 rounded-full font-mono"
                  style={{
                    background: 'rgba(239,68,68,0.12)',
                    color: 'var(--status-hallucinated)',
                  }}
                >
                  {t('notif.newCount', { n: unreadCount })}
                </span>
              )}
            </div>
            {unreadCount > 0 && (
              <button
                type="button"
                onClick={handleMarkAllRead}
                className="flex items-center gap-1 text-2xs font-medium transition-opacity hover:opacity-80"
                style={{ color: 'var(--text-secondary)' }}
              >
                <CheckCheck className="w-3 h-3" />
                {t('notif.markAllRead')}
              </button>
            )}
          </div>

          {/* Body */}
          <div className="max-h-80 overflow-y-auto divide-y" style={{ borderColor: 'var(--border-subtle)' }}>
            {loading ? (
              <div className="p-6 text-center text-xs" style={{ color: 'var(--text-muted)' }}>
                {t('notif.loading')}
              </div>
            ) : items.length === 0 ? (
              <div className="p-6 text-center space-y-1">
                <Bell className="w-5 h-5 mx-auto opacity-30" style={{ color: 'var(--text-muted)' }} />
                <p className="text-xs font-medium" style={{ color: 'var(--text-secondary)' }}>
                  {t('notif.emptyTitle')}
                </p>
                <p className="text-2xs" style={{ color: 'var(--text-xmuted)' }}>
                  {t('notif.emptyDesc')}
                </p>
              </div>
            ) : (
              items.map((item) => {
                const isFailed = item.type === 'analysis_failed';
                return (
                  <button
                    key={item.id}
                    type="button"
                    onClick={() => handleItemClick(item)}
                    className="w-full text-left px-3.5 py-2.5 flex items-start gap-2.5 transition-colors hover:bg-white/[0.03]"
                    style={{
                      background: item.isRead ? 'transparent' : 'rgba(59,130,246,0.05)',
                      borderBottom: '1px solid var(--border-subtle)',
                    }}
                  >
                    <div className="mt-0.5 flex-shrink-0">
                      {isFailed ? (
                        <AlertCircle className="w-4 h-4" style={{ color: 'var(--status-hallucinated)' }} />
                      ) : item.type === 'analysis_complete' ? (
                        <CheckCircle2 className="w-4 h-4" style={{ color: 'var(--status-verified)' }} />
                      ) : (
                        <FileText className="w-4 h-4" style={{ color: 'var(--text-muted)' }} />
                      )}
                    </div>
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center justify-between gap-2">
                        <p
                          className="text-xs truncate"
                          style={{
                            color: 'var(--text-primary)',
                            fontWeight: item.isRead ? 500 : 600,
                          }}
                        >
                          {item.title}
                        </p>
                        <span className="text-2xs flex-shrink-0" style={{ color: 'var(--text-xmuted)' }}>
                          {formatRelativeTime(item.createdAt)}
                        </span>
                      </div>
                      <p className="text-2xs mt-0.5 line-clamp-2 leading-relaxed" style={{ color: 'var(--text-muted)' }}>
                        {item.message}
                      </p>
                    </div>
                    {!item.isRead && (
                      <span
                        className="w-1.5 h-1.5 rounded-full mt-1.5 flex-shrink-0"
                        style={{ background: '#3b82f6' }}
                      />
                    )}
                  </button>
                );
              })
            )}
          </div>
        </div>
      )}
    </div>
  );
};
