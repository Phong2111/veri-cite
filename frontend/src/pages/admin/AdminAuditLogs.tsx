import React, { useEffect, useState } from 'react';
import {
  ScrollText,
  Search,
  Filter,
  Download,
  Lock,
  Unlock,
  KeyRound,
  FileText,
  Trash2,
  Shield,
  Settings,
  Edit3,
  ChevronLeft,
  ChevronRight,
  AlertOctagon,
  UserPlus,
} from 'lucide-react';
import { adminApi } from '../../services/adminApi';
import { useLiveData } from '../../hooks/useLiveData';
import { RefreshControl } from '../../components/ui/RefreshControl';
import { AuditAction } from '../../types/admin';
import { useLanguage } from '../../contexts/LanguageContext';

const getActionIcon = (action: AuditAction) => {
  switch (action) {
    case 'LOGIN_SUCCESS':
      return <Lock className="w-3.5 h-3.5 text-emerald-400" />;
    case 'LOGIN_FAIL':
      return <AlertOctagon className="w-3.5 h-3.5 text-red-400" />;
    case 'RESET_PASSWORD':
    case 'CHANGE_PASSWORD':
      return <KeyRound className="w-3.5 h-3.5 text-amber-400" />;
    case 'REGISTER':
    case 'CREATE_USER':
      return <UserPlus className="w-3.5 h-3.5 text-blue-400" />;
    case 'LOCK_USER':
      return <Lock className="w-3.5 h-3.5 text-red-400" />;
    case 'UNLOCK_USER':
      return <Unlock className="w-3.5 h-3.5 text-emerald-400" />;
    case 'DELETE_USER':
      return <Trash2 className="w-3.5 h-3.5 text-red-400" />;
    case 'CHANGE_ROLE':
    case 'UPDATE_USER':
    case 'UPDATE_PROFILE':
      return <Shield className="w-3.5 h-3.5 text-amber-400" />;
    case 'UPLOAD_DOCUMENT':
      return <FileText className="w-3.5 h-3.5 text-blue-400" />;
    case 'DELETE_DOCUMENT':
      return <Trash2 className="w-3.5 h-3.5 text-red-400" />;
    case 'CITATION_OVERRIDE':
      return <Edit3 className="w-3.5 h-3.5 text-amber-400" />;
    case 'CHANGE_SETTINGS':
    case 'UPDATE_USER_SETTINGS':
      return <Settings className="w-3.5 h-3.5 text-purple-400" />;
    default:
      return <ScrollText className="w-3.5 h-3.5" style={{ color: 'var(--text-muted)' }} />;
  }
};

export const AdminAuditLogs: React.FC = () => {
  const { t, lang } = useLanguage();
  const locale = lang === 'vi' ? 'vi-VN' : 'en-US';
  const [search, setSearch] = useState('');
  const [debouncedSearch, setDebouncedSearch] = useState('');
  const [actionFilter, setActionFilter] = useState<string>('all');
  const [page, setPage] = useState(1);
  const pageSize = 15;
  const [exporting, setExporting] = useState(false);

  const { data, error, loading, refreshing, lastUpdated, refresh } = useLiveData(
    (signal) =>
      adminApi.getAuditLogs(
        {
          search: debouncedSearch || undefined,
          action: actionFilter !== 'all' ? actionFilter : undefined,
          page,
          pageSize,
        },
        signal,
      ),
    [debouncedSearch, actionFilter, page],
    { intervalMs: 10000, topics: ['audit'] },
  );
  const logs = data?.items ?? [];
  const total = data?.total ?? 0;
  const totalPages = data?.totalPages ?? 1;

  useEffect(() => {
    const t = setTimeout(() => {
      setDebouncedSearch(search.trim());
      setPage(1);
    }, 300);
    return () => clearTimeout(t);
  }, [search]);

  /** Export ALL records matching the current filters (not just the visible page). */
  const handleExportCSV = async () => {
    setExporting(true);
    try {
      const all: typeof logs = [];
      let p = 1;
      let pages = 1;
      do {
        const res = await adminApi.getAuditLogs({
          search: debouncedSearch || undefined,
          action: actionFilter !== 'all' ? actionFilter : undefined,
          page: p,
          pageSize: 100,
        });
        all.push(...res.items);
        pages = res.totalPages;
        p += 1;
      } while (p <= pages && p <= 50);

      const esc = (v: string) => `"${v.replace(/"/g, '""')}"`;
      const headers = [
        'ID',
        t('admin.audit.col.action'),
        t('admin.audit.col.actor'),
        t('admin.audit.col.target'),
        t('admin.audit.col.detail'),
        t('admin.audit.col.ip'),
        t('admin.audit.col.time'),
      ];
      const rows = all.map((l) =>
        [l.id, l.action, esc(l.userName || t('admin.audit.systemActor')), esc(l.targetLabel || ''), esc(l.detail || ''), l.ip || '', l.createdAt].join(','),
      );
      const blob = new Blob(['\uFEFF' + [headers.join(','), ...rows].join('\n')], { type: 'text/csv;charset=utf-8' });
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `audit_logs_${new Date().toISOString().slice(0, 10)}.csv`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      URL.revokeObjectURL(url);
    } catch {
      /* surfaced by the live error indicator on next refresh */
    } finally {
      setExporting(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-xl font-semibold tracking-tight" style={{ color: 'var(--text-primary)' }}>
            {t('admin.audit.title')}
          </h1>
          <p className="text-xs mt-0.5" style={{ color: 'var(--text-muted)' }}>
            {t('admin.audit.subtitle')}
          </p>
        </div>

        <div className="flex items-center gap-3">
          <RefreshControl
            refreshing={refreshing}
            lastUpdated={lastUpdated}
            onRefresh={refresh}
            error={error}
            intervalSec={10}
          />
          <button
            onClick={handleExportCSV}
            disabled={logs.length === 0 || exporting}
            className="px-3 py-1.5 rounded-lg text-xs font-medium flex items-center gap-1.5 border transition-all hover:opacity-90 disabled:opacity-50"
            style={{
              background: 'var(--bg-card)',
              borderColor: 'var(--border-default)',
              color: 'var(--text-primary)',
            }}
          >
            <Download className="w-3.5 h-3.5" />
            <span>{exporting ? t('admin.audit.exporting') : t('admin.audit.exportCsv')}</span>
          </button>
        </div>
      </div>

      {/* Filter and Search Bar */}
      <div
        className="rounded-xl p-3 border flex flex-col sm:flex-row items-center justify-between gap-3"
        style={{
          background: 'var(--bg-card)',
          borderColor: 'var(--border-default)',
        }}
      >
        <div className="relative w-full sm:w-72">
          <Search className="w-3.5 h-3.5 absolute left-3 top-2.5" style={{ color: 'var(--text-muted)' }} />
          <input
            type="text"
            placeholder={t('admin.audit.searchPlaceholder')}
            value={search}
            onChange={(e) => {
              setSearch(e.target.value);
              setPage(1);
            }}
            className="w-full pl-9 pr-3 py-1.5 rounded-lg text-xs outline-none"
            style={{
              background: 'var(--bg-elevated)',
              border: '1px solid var(--border-subtle)',
              color: 'var(--text-primary)',
            }}
          />
        </div>

        <div className="flex items-center gap-2 w-full sm:w-auto">
          <div className="flex items-center gap-1.5 text-xs" style={{ color: 'var(--text-secondary)' }}>
            <Filter className="w-3.5 h-3.5" />
            <span>{t('admin.audit.actionLabel')}</span>
          </div>
          <select
            value={actionFilter}
            onChange={(e) => {
              setActionFilter(e.target.value);
              setPage(1);
            }}
            className="px-2.5 py-1.5 rounded-lg text-xs outline-none"
            style={{
              background: 'var(--bg-elevated)',
              border: '1px solid var(--border-subtle)',
              color: 'var(--text-primary)',
            }}
          >
            <option value="all">{t('admin.audit.allActions')}</option>
            {[
              'LOGIN_SUCCESS', 'LOGIN_FAIL', 'REGISTER', 'UPDATE_PROFILE', 'CHANGE_PASSWORD',
              'UPDATE_USER_SETTINGS', 'UPLOAD_DOCUMENT', 'DELETE_DOCUMENT',
              'CREATE_USER', 'UPDATE_USER', 'CHANGE_ROLE', 'LOCK_USER', 'UNLOCK_USER', 'DELETE_USER',
              'RESET_PASSWORD', 'ASSIGN_OWNER', 'CITATION_OVERRIDE', 'CHANGE_SETTINGS',
            ].map((a) => (
              <option key={a} value={a}>
                {a.split('_').map((w) => w[0] + w.slice(1).toLowerCase()).join(' ')}
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Audit Logs Table */}
      <div
        className="rounded-xl overflow-hidden border"
        style={{
          background: 'var(--bg-card)',
          borderColor: 'var(--border-default)',
        }}
      >
        {loading && !data ? (
          <div className="flex flex-col items-center justify-center p-12 gap-3">
            <div
              className="w-7 h-7 rounded-full border-2 border-t-transparent animate-spin"
              style={{ borderColor: 'var(--admin-accent-border)', borderTopColor: 'var(--admin-accent)' }}
            />
            <p className="text-xs" style={{ color: 'var(--text-muted)' }}>
              {t('admin.audit.loading')}
            </p>
          </div>
        ) : logs.length === 0 ? (
          <div className="p-12 text-center text-xs" style={{ color: 'var(--text-muted)' }}>
            {t('admin.audit.empty')}
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-xs">
              <thead>
                <tr
                  className="text-left font-medium border-b"
                  style={{
                    background: 'var(--bg-elevated)',
                    borderColor: 'var(--border-subtle)',
                    color: 'var(--text-muted)',
                  }}
                >
                  <th className="py-2.5 px-4 w-12 text-center">{t('admin.audit.col.type')}</th>
                  <th className="py-2.5 px-3">{t('admin.audit.col.action')}</th>
                  <th className="py-2.5 px-3">{t('admin.audit.col.actor')}</th>
                  <th className="py-2.5 px-3">{t('admin.audit.col.target')}</th>
                  <th className="py-2.5 px-3">{t('admin.audit.col.detail')}</th>
                  <th className="py-2.5 px-3">{t('admin.audit.col.ip')}</th>
                  <th className="py-2.5 px-3 text-right">{t('admin.audit.col.time')}</th>
                </tr>
              </thead>
              <tbody className="divide-y" style={{ borderColor: 'var(--border-subtle)' }}>
                {logs.map((log) => (
                  <tr
                    key={log.id}
                    className="hover-row transition-colors"
                    style={{ color: 'var(--text-secondary)' }}
                  >
                    <td className="py-3 px-4 text-center">
                      <div
                        className="w-6 h-6 rounded-lg mx-auto flex items-center justify-center"
                        style={{ background: 'var(--bg-elevated)', border: '1px solid var(--border-subtle)' }}
                      >
                        {getActionIcon(log.action)}
                      </div>
                    </td>

                    <td className="py-3 px-3">
                      <span
                        className="font-mono text-2xs font-semibold px-2 py-0.5 rounded"
                        style={{
                          background: 'var(--bg-elevated)',
                          border: '1px solid var(--border-default)',
                          color: 'var(--text-primary)',
                        }}
                      >
                        {log.action}
                      </span>
                    </td>

                    <td className="py-3 px-3">
                      <span className="font-medium text-xs block" style={{ color: 'var(--text-primary)' }}>
                        {log.userName || t('admin.audit.systemActor')}
                      </span>
                      {log.userId && (
                        <span className="font-mono text-3xs" style={{ color: 'var(--text-muted)' }}>ID: {log.userId}</span>
                      )}
                    </td>

                    <td className="py-3 px-3">
                      <span className="font-semibold text-xs block truncate max-w-[180px]" style={{ color: 'var(--text-primary)' }}>
                        {log.targetLabel || '—'}
                      </span>
                      {log.targetType && (
                        <span className="font-mono text-3xs uppercase" style={{ color: 'var(--text-muted)' }}>{log.targetType}</span>
                      )}
                    </td>

                    <td className="py-3 px-3 max-w-xs">
                      <p className="line-clamp-2 text-2xs" style={{ color: 'var(--text-secondary)' }}>
                        {log.detail || '—'}
                      </p>
                    </td>

                    <td className="py-3 px-3 font-mono text-2xs" style={{ color: 'var(--text-secondary)' }}>
                      {log.ip || '127.0.0.1'}
                    </td>

                    <td className="py-3 px-3 text-right font-mono text-2xs whitespace-nowrap" style={{ color: 'var(--text-secondary)' }}>
                      {new Date(log.createdAt).toLocaleString(locale)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {/* Pagination Bar */}
        <div
          className="p-3 border-t flex items-center justify-between text-xs"
          style={{ borderColor: 'var(--border-subtle)', background: 'var(--bg-elevated)' }}
        >
          <span style={{ color: 'var(--text-muted)' }}>
            {t('admin.audit.showing', {
              shown: logs.length,
              total,
              page,
              pages: totalPages,
            })}
          </span>

          <div className="flex items-center gap-1.5">
            <button
              onClick={() => setPage((p) => Math.max(1, p - 1))}
              disabled={page <= 1}
              className="p-1.5 rounded-lg border hover:opacity-80 disabled:opacity-40"
              style={{ background: 'var(--bg-card)', borderColor: 'var(--border-default)' }}
            >
              <ChevronLeft className="w-3.5 h-3.5" />
            </button>
            <span className="px-2 font-mono text-xs">{page}</span>
            <button
              onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
              disabled={page >= totalPages}
              className="p-1.5 rounded-lg border hover:opacity-80 disabled:opacity-40"
              style={{ background: 'var(--bg-card)', borderColor: 'var(--border-default)' }}
            >
              <ChevronRight className="w-3.5 h-3.5" />
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AdminAuditLogs;
