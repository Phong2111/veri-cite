import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Search,
  Trash2,
  FileText,
  AlertTriangle,
  ChevronLeft,
  ChevronRight,
  UserCheck,
  X,
  CheckSquare,
  Square,
  ExternalLink,
} from 'lucide-react';
import { adminApi } from '../../services/adminApi';
import { useLiveData } from '../../hooks/useLiveData';
import { RefreshControl } from '../../components/ui/RefreshControl';
import { AdminDocumentItem, AdminUser } from '../../types/admin';
import { useLanguage } from '../../contexts/LanguageContext';
import { docStatusLabel } from '../../i18n';

/** Backend stores UTC 'YYYY-MM-DD HH:MM:SS'; parse reliably. */
const formatDocDate = (doc: AdminDocumentItem) => {
  const raw = doc.createdAt;
  const d = raw ? new Date(raw.includes('T') ? raw : raw.replace(' ', 'T') + 'Z') : new Date(doc.uploadDate);
  return isNaN(d.getTime())
    ? doc.uploadDate
    : d.toLocaleDateString('en-GB', { day: '2-digit', month: 'short', year: 'numeric' });
};

// ─── Helpers ───────────────────────────────────────────────────────────────────
const getIntegrityColor = (score: number) =>
  score === 0
    ? 'var(--text-muted)'
    : score >= 80
      ? 'var(--status-verified)'
      : score >= 65
        ? 'var(--status-suspicious)'
        : 'var(--status-hallucinated)';

const StatusPill: React.FC<{ status: string }> = ({ status }) => {
  const { lang } = useLanguage();
  const map: Record<string, { bg: string; color: string; border: string }> = {
    COMPLETED: {
      bg: 'var(--status-verified-bg)',
      color: 'var(--status-verified)',
      border: 'var(--status-verified-border)',
    },
    PROCESSING: {
      bg: 'rgba(99,102,241,0.08)',
      color: '#818cf8',
      border: 'rgba(99,102,241,0.22)',
    },
    FAILED: {
      bg: 'var(--status-hallucinated-bg)',
      color: 'var(--status-hallucinated)',
      border: 'var(--status-hallucinated-border)',
    },
  };
  const s = map[status] ?? map.FAILED;
  return (
    <span
      className="text-2xs font-medium px-1.5 py-0.5 rounded-full"
      style={{ background: s.bg, color: s.color, border: `1px solid ${s.border}` }}
    >
      {docStatusLabel(lang, status)}
    </span>
  );
};

const inputStyle: React.CSSProperties = {
  background: 'var(--bg-card)',
  border: '1px solid var(--border-default)',
  color: 'var(--text-primary)',
  borderRadius: '0.5rem',
  padding: '0.375rem 0.625rem',
  fontSize: '0.75rem',
  outline: 'none',
};

const Modal: React.FC<{ title: string; onClose: () => void; children: React.ReactNode }> = ({ title, onClose, children }) => (
  <div className="fixed inset-0 z-50 flex items-center justify-center p-4" style={{ background: 'rgba(0,0,0,0.7)' }} onClick={(e) => e.target === e.currentTarget && onClose()}>
    <div className="w-full max-w-md rounded-xl p-6" style={{ background: 'var(--bg-elevated)', border: '1px solid var(--border-default)' }}>
      <div className="flex items-center justify-between mb-5">
        <h3 className="text-sm font-semibold" style={{ color: 'var(--text-primary)' }}>{title}</h3>
        <button onClick={onClose} style={{ color: 'var(--text-muted)' }}><X className="w-4 h-4" /></button>
      </div>
      {children}
    </div>
  </div>
);

// ─── Main Component ─────────────────────────────────────────────────────────────
export const AdminDocuments: React.FC = () => {
  const { t } = useLanguage();
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState('');
  const [debouncedSearch, setDebouncedSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState('all');
  const [ownerFilter, setOwnerFilter] = useState('all'); // all | __orphan__
  const [selected, setSelected] = useState<Set<string>>(new Set());
  const [deleteDoc, setDeleteDoc] = useState<AdminDocumentItem | null>(null);
  const [assignDoc, setAssignDoc] = useState<AdminDocumentItem | null>(null);
  const [newOwnerId, setNewOwnerId] = useState('');
  const [owners, setOwners] = useState<AdminUser[]>([]);
  const [toast, setToast] = useState('');
  const [busy, setBusy] = useState(false);
  const PAGE_SIZE = 8;

  const showToast = (msg: string) => {
    setToast(msg);
    setTimeout(() => setToast(''), 3500);
  };

  const { data, error, loading, refreshing, lastUpdated, refresh } = useLiveData(
    async (signal) => {
      const [list, orphans] = await Promise.all([
        adminApi.getDocuments(
          {
            search: debouncedSearch || undefined,
            status: statusFilter as 'COMPLETED' | 'PROCESSING' | 'FAILED' | 'all',
            ownerId: ownerFilter === 'all' ? undefined : ownerFilter,
            page,
            pageSize: PAGE_SIZE,
          },
          signal,
        ),
        adminApi.getDocuments({ ownerId: '__orphan__', page: 1, pageSize: 1 }, signal).catch(() => null),
      ]);
      return { list, orphanTotal: orphans?.total ?? 0 };
    },
    [debouncedSearch, statusFilter, ownerFilter, page],
    { intervalMs: 15000, topics: ['documents', 'users'] },
  );
  const docs = data?.list.items ?? [];
  const total = data?.list.total ?? 0;
  const orphanCount = data?.orphanTotal ?? 0;
  const load = refresh;

  useEffect(() => {
    const t = setTimeout(() => {
      setDebouncedSearch(search.trim());
      setPage(1);
    }, 300);
    return () => clearTimeout(t);
  }, [search]);

  // Drop selections that are no longer on the current page after a refresh
  useEffect(() => {
    if (!data) return;
    const ids = new Set(data.list.items.map((d) => d.id));
    setSelected((prev) => {
      const next = new Set([...prev].filter((id) => ids.has(id)));
      return next.size === prev.size ? prev : next;
    });
    if (data.list.totalPages > 0 && page > data.list.totalPages) setPage(data.list.totalPages);
  }, [data, page]);

  // Load assignable owners when the assign modal opens
  useEffect(() => {
    if (!assignDoc) return;
    adminApi.getUsers({ pageSize: 100, status: 'active' }).then((r) => setOwners(r.items)).catch(() => setOwners([]));
  }, [assignDoc]);

  const totalPages = Math.ceil(total / PAGE_SIZE);
  const pageNumbers = Array.from({ length: totalPages }, (_, i) => i + 1).filter(
    (n) => n === 1 || n === totalPages || Math.abs(n - page) <= 1,
  );

  const toggleSelect = (id: string) => {
    setSelected((prev) => {
      const next = new Set(prev);
      next.has(id) ? next.delete(id) : next.add(id);
      return next;
    });
  };

  const toggleSelectAll = () => {
    setSelected(selected.size === docs.length ? new Set() : new Set(docs.map((d) => d.id)));
  };

  const handleDelete = async () => {
    if (!deleteDoc) return;
    setBusy(true);
    try {
      await adminApi.deleteDocument(deleteDoc.id);
      setDeleteDoc(null);
      showToast(t('admin.docs.deletedToast'));
      await load();
    } catch (e: any) {
      showToast(`⚠️ ${e?.message || 'Delete failed'}`);
    } finally {
      setBusy(false);
    }
  };

  const handleBulkDelete = async () => {
    const ids = [...selected];
    setBusy(true);
    const results = await Promise.allSettled(ids.map((id) => adminApi.deleteDocument(id)));
    const failed = results.filter((r) => r.status === 'rejected').length;
    setSelected(new Set());
    showToast(failed ? `⚠️ ${ids.length - failed} deleted, ${failed} failed` : `${ids.length} documents deleted`);
    await load();
    setBusy(false);
  };

  const handleAssign = async () => {
    if (!assignDoc || !newOwnerId) return;
    setBusy(true);
    try {
      await adminApi.assignDocumentOwner(assignDoc.id, newOwnerId);
      setAssignDoc(null);
      setNewOwnerId('');
      showToast(t('admin.docs.assignedToast'));
      await load();
    } catch (e: any) {
      showToast(`⚠️ ${e?.message || 'Assign failed'}`);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="space-y-5">
      {/* Header */}
      <div className="flex items-end justify-between gap-4">
        <div>
          <p className="text-xs font-medium mb-0.5" style={{ color: 'var(--admin-accent-muted)' }}>{t('admin.docs.eyebrow')}</p>
          <h1 className="text-2xl font-semibold tracking-tight" style={{ color: 'var(--text-primary)' }}>{t('admin.docs.title')}</h1>
        </div>
        <div className="flex items-center gap-3">
          <RefreshControl
            refreshing={refreshing}
            lastUpdated={lastUpdated}
            onRefresh={refresh}
            error={error}
            intervalSec={15}
          />
          {selected.size > 0 && (
            <button
              onClick={handleBulkDelete}
              disabled={busy}
              className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium transition-all disabled:opacity-60"
              style={{ background: 'var(--status-hallucinated-bg)', border: '1px solid var(--status-hallucinated-border)', color: 'var(--status-hallucinated)' }}
            >
              <Trash2 className="w-3.5 h-3.5" />
              {t('admin.docs.deleteSelected', { n: selected.size })}
            </button>
          )}
        </div>
      </div>

      {error && !data && (
        <p className="text-xs" style={{ color: 'var(--status-hallucinated)' }}>⚠️ {error}</p>
      )}

      {/* Orphan banner */}
      {orphanCount > 0 && (
        <div
          className="flex items-center gap-3 rounded-xl px-4 py-3"
          style={{ background: 'var(--status-suspicious-bg)', border: '1px solid var(--status-suspicious-border)' }}
        >
          <AlertTriangle className="w-4 h-4 flex-shrink-0" style={{ color: 'var(--status-suspicious)' }} />
          <p className="text-xs flex-1" style={{ color: 'var(--text-secondary)' }}>
            {t('admin.docs.orphanBanner', { n: orphanCount })}{' '}
            <button className="underline" onClick={() => { setOwnerFilter(ownerFilter === 'all' ? '__orphan__' : 'all'); setPage(1); }}>
              {ownerFilter === '__orphan__' ? t('admin.docs.showAll') : t('admin.docs.showOrphans')}
            </button>
          </p>
        </div>
      )}

      {/* Filters */}
      <div className="rounded-xl p-4 flex flex-wrap gap-3 items-center" style={{ background: 'var(--bg-card)', border: '1px solid var(--border-default)' }}>
        <div className="relative flex-1 min-w-48">
          <Search className="absolute left-2.5 top-1/2 -translate-y-1/2 w-3.5 h-3.5" style={{ color: 'var(--text-muted)' }} />
          <input
            id="doc-search"
            type="text"
            placeholder={t('admin.docs.searchPlaceholder')}
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full pl-8 pr-3 py-1.5 rounded-lg text-xs"
            style={inputStyle}
          />
        </div>
        <select
          id="doc-status-filter"
          value={statusFilter}
          onChange={(e) => { setStatusFilter(e.target.value); setPage(1); }}
          className="px-2.5 py-1.5 rounded-lg text-xs"
          style={{ ...inputStyle, width: 'auto', cursor: 'pointer' }}
        >
          <option value="all">{t('admin.docs.allStatuses')}</option>
          <option value="COMPLETED">{t('docStatus.COMPLETED')}</option>
          <option value="PROCESSING">{t('docStatus.PROCESSING')}</option>
          <option value="FAILED">{t('docStatus.FAILED')}</option>
        </select>
        <span className="text-xs ml-auto" style={{ color: 'var(--text-muted)' }}>{t('admin.docs.count', { n: total })}</span>
      </div>

      {/* Table */}
      <div className="rounded-xl overflow-hidden" style={{ border: '1px solid var(--border-default)' }}>
        <table className="w-full text-xs">
          <thead>
            <tr style={{ background: 'var(--bg-elevated)', borderBottom: '1px solid var(--border-subtle)' }}>
              <th className="px-4 py-2.5 w-8">
                <button onClick={toggleSelectAll} style={{ color: selected.size === docs.length && docs.length > 0 ? 'var(--admin-accent)' : 'var(--text-muted)' }}>
                  {selected.size === docs.length && docs.length > 0 ? <CheckSquare className="w-4 h-4" /> : <Square className="w-4 h-4" />}
                </button>
              </th>
              {[
                t('admin.docs.col.filename'),
                t('admin.docs.col.owner'),
                t('admin.docs.col.status'),
                t('admin.docs.col.citations'),
                t('admin.docs.col.integrity'),
                t('admin.docs.col.date'),
                '',
              ].map((h, idx) => (
                <th key={idx} className="px-4 py-2.5 text-left font-medium" style={{ color: 'var(--text-muted)' }}>{h}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {loading && !data ? (
              [...Array(4)].map((_, i) => (
                <tr key={i} style={{ borderBottom: '1px solid var(--border-subtle)' }}>
                  {[...Array(8)].map((__, j) => (
                    <td key={j} className="px-4 py-3">
                      <div className="h-3 rounded animate-pulse" style={{ background: 'var(--bg-elevated)', width: j === 1 ? '80%' : '60%' }} />
                    </td>
                  ))}
                </tr>
              ))
            ) : docs.length === 0 ? (
              <tr>
                <td colSpan={8} className="text-center py-12">
                  <FileText className="w-8 h-8 mx-auto mb-2" style={{ color: 'var(--text-xmuted)' }} />
                  <p className="text-xs" style={{ color: 'var(--text-muted)' }}>{t('admin.docs.empty')}</p>
                </td>
              </tr>
            ) : (
              docs.map((doc, i) => (
                <tr
                  key={doc.id}
                  style={{
                    background: selected.has(doc.id)
                      ? 'var(--admin-accent-bg)'
                      : i % 2 === 0
                        ? 'var(--bg-card)'
                        : 'var(--bg-surface)',
                    borderBottom: '1px solid var(--border-subtle)',
                  }}
                >
                  <td className="px-4 py-3">
                    <button onClick={() => toggleSelect(doc.id)} style={{ color: selected.has(doc.id) ? 'var(--admin-accent)' : 'var(--text-muted)' }}>
                      {selected.has(doc.id) ? <CheckSquare className="w-4 h-4" /> : <Square className="w-4 h-4" />}
                    </button>
                  </td>
                  <td className="px-4 py-3">
                    <div className="flex items-center gap-2">
                      <FileText className="w-3.5 h-3.5 flex-shrink-0" style={{ color: 'var(--text-muted)' }} />
                      <span className="font-medium truncate max-w-[200px]" style={{ color: 'var(--text-primary)' }}>{doc.filename}</span>
                    </div>
                    <p className="text-2xs mt-0.5" style={{ color: 'var(--text-xmuted)' }}>{doc.fileSize}</p>
                  </td>
                  <td className="px-4 py-3">
                    {doc.owner ? (
                      <div className="flex items-center gap-1.5">
                        {doc.owner.avatar && (
                          <img src={doc.owner.avatar} alt={doc.owner.name} className="w-5 h-5 rounded-full" />
                        )}
                        <div>
                          <p className="font-medium" style={{ color: 'var(--text-primary)' }}>{doc.owner.name}</p>
                          <p className="text-2xs" style={{ color: 'var(--text-xmuted)' }}>{doc.owner.email}</p>
                        </div>
                      </div>
                    ) : (
                      <span className="text-2xs font-medium px-1.5 py-0.5 rounded-full" style={{ background: 'var(--status-suspicious-bg)', color: 'var(--status-suspicious)', border: '1px solid var(--status-suspicious-border)' }}>
                        {t('common.orphan')}
                      </span>
                    )}
                  </td>
                  <td className="px-4 py-3"><StatusPill status={doc.status} /></td>
                  <td className="px-4 py-3 tabular-nums" style={{ color: 'var(--text-secondary)' }}>
                    <span title={`${doc.verified}V · ${doc.suspicious}S · ${doc.hallucinated}H`}>
                      {doc.totalCitations}
                    </span>
                  </td>
                  <td className="px-4 py-3">
                    <span className="font-semibold tabular-nums" style={{ color: getIntegrityColor(doc.integrityScore) }}>
                      {doc.integrityScore === 0 ? '—' : doc.integrityScore}
                    </span>
                  </td>
                  <td className="px-4 py-3" style={{ color: 'var(--text-muted)' }}>
                    {formatDocDate(doc)}
                  </td>
                  <td className="px-4 py-3">
                    <div className="flex items-center gap-1 justify-end">
                      <Link
                        to={`/reports/${doc.id}`}
                        title={t('common.viewReport')}
                        className="p-1.5 rounded-md transition-colors"
                        style={{ color: 'var(--text-muted)' }}
                        onMouseEnter={(e) => (e.currentTarget.style.color = 'var(--admin-accent-text)')}
                        onMouseLeave={(e) => (e.currentTarget.style.color = 'var(--text-muted)')}
                      >
                        <ExternalLink className="w-3.5 h-3.5" />
                      </Link>
                      <button
                        title={doc.owner ? t('admin.docs.reassignOwner') : t('admin.docs.assignOwner')}
                        onClick={() => { setAssignDoc(doc); setNewOwnerId(doc.owner?.id ?? ''); }}
                        className="p-1.5 rounded-md transition-colors"
                        style={{ color: doc.owner ? 'var(--text-muted)' : 'var(--status-suspicious)' }}
                        onMouseEnter={(e) => {
                          if (doc.owner) e.currentTarget.style.color = 'var(--text-primary)';
                        }}
                        onMouseLeave={(e) => {
                          if (doc.owner) e.currentTarget.style.color = 'var(--text-muted)';
                        }}
                      >
                        <UserCheck className="w-3.5 h-3.5" />
                      </button>
                      <button
                        title={t('admin.docs.deleteTitle')}
                        onClick={() => setDeleteDoc(doc)}
                        className="p-1.5 rounded-md transition-colors"
                        style={{ color: 'var(--text-muted)' }}
                        onMouseEnter={(e) => (e.currentTarget.style.color = 'var(--status-hallucinated)')}
                        onMouseLeave={(e) => (e.currentTarget.style.color = 'var(--text-muted)')}
                      >
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>
                    </div>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {/* Pagination */}
      {totalPages > 1 && (
        <div className="flex items-center justify-between">
          <p className="text-xs" style={{ color: 'var(--text-muted)' }}>{t('common.pageOf', { page, total: totalPages })}</p>
          <div className="flex items-center gap-1">
            <button onClick={() => setPage((p) => Math.max(1, p - 1))} disabled={page === 1} className="p-1.5 rounded-md transition-colors disabled:opacity-30" style={{ color: 'var(--text-secondary)', border: '1px solid var(--border-default)' }}>
              <ChevronLeft className="w-3.5 h-3.5" />
            </button>
            {pageNumbers.map((n, idx) => (
              <React.Fragment key={n}>
                {idx > 0 && n - pageNumbers[idx - 1] > 1 && (
                  <span className="text-xs px-1" style={{ color: 'var(--text-muted)' }}>…</span>
                )}
                <button onClick={() => setPage(n)} className="w-7 h-7 rounded-md text-xs transition-all"
                  style={page === n ? { background: 'var(--admin-accent-bg)', border: '1px solid var(--admin-accent-border)', color: 'var(--admin-accent-text)', fontWeight: 600 } : { color: 'var(--text-secondary)', border: '1px solid var(--border-subtle)' }}>
                  {n}
                </button>
              </React.Fragment>
            ))}
            <button onClick={() => setPage((p) => Math.min(totalPages, p + 1))} disabled={page === totalPages} className="p-1.5 rounded-md transition-colors disabled:opacity-30" style={{ color: 'var(--text-secondary)', border: '1px solid var(--border-default)' }}>
              <ChevronRight className="w-3.5 h-3.5" />
            </button>
          </div>
        </div>
      )}

      {/* Delete confirm */}
      {deleteDoc && (
        <Modal title={t('admin.docs.deleteTitle')} onClose={() => setDeleteDoc(null)}>
          <div className="space-y-4">
            <div className="flex items-center gap-3 p-3 rounded-lg" style={{ background: 'var(--status-hallucinated-bg)', border: '1px solid var(--status-hallucinated-border)' }}>
              <AlertTriangle className="w-4 h-4 flex-shrink-0" style={{ color: 'var(--status-hallucinated)' }} />
              <p className="text-xs" style={{ color: 'var(--text-secondary)' }}>
                {t('admin.docs.deleteDesc', { name: deleteDoc.filename })}
              </p>
            </div>
            <div className="flex justify-end gap-2">
              <button onClick={() => setDeleteDoc(null)} className="px-3 py-1.5 rounded-lg text-xs" style={{ background: 'var(--bg-card)', border: '1px solid var(--border-default)', color: 'var(--text-secondary)' }}>{t('common.cancel')}</button>
              <button onClick={handleDelete} disabled={busy} className="px-3 py-1.5 rounded-lg text-xs font-medium disabled:opacity-60" style={{ background: 'var(--status-hallucinated-bg)', border: '1px solid var(--status-hallucinated-border)', color: 'var(--status-hallucinated)' }}>{t('common.delete')}</button>
            </div>
          </div>
        </Modal>
      )}

      {/* Assign / Reassign owner */}
      {assignDoc && (
        <Modal title={assignDoc.owner ? t('admin.docs.reassignOwner') : t('admin.docs.assignOwner')} onClose={() => setAssignDoc(null)}>
          <div className="space-y-4">
            <p className="text-xs" style={{ color: 'var(--text-secondary)' }}>
              {t('admin.docs.assignDesc', { name: assignDoc.filename })}
            </p>
            <select
              value={newOwnerId}
              onChange={(e) => setNewOwnerId(e.target.value)}
              className="w-full px-3 py-1.5 rounded-lg text-xs"
              style={{ ...inputStyle, cursor: 'pointer' }}
            >
              <option value="">{t('admin.docs.selectUser')}</option>
              {owners.map((u) => (
                <option key={u.id} value={u.id}>{u.name} ({u.email})</option>
              ))}
            </select>
            <div className="flex justify-end gap-2">
              <button onClick={() => setAssignDoc(null)} className="px-3 py-1.5 rounded-lg text-xs" style={{ background: 'var(--bg-card)', border: '1px solid var(--border-default)', color: 'var(--text-secondary)' }}>{t('common.cancel')}</button>
              <button onClick={handleAssign} disabled={!newOwnerId || busy} className="px-3 py-1.5 rounded-lg text-xs font-medium disabled:opacity-50" style={{ background: 'var(--admin-accent-bg)', border: '1px solid var(--admin-accent-border)', color: 'var(--admin-accent-text)' }}>{t('admin.docs.assignBtn')}</button>
            </div>
          </div>
        </Modal>
      )}

      {/* Toast */}
      {toast && (
        <div className="fixed bottom-5 right-5 px-4 py-2.5 rounded-lg text-xs font-medium z-50" style={{ background: 'var(--bg-elevated)', border: '1px solid var(--admin-accent-border)', color: 'var(--text-primary)', boxShadow: '0 4px 20px rgba(0,0,0,0.3)' }}>
          {toast}
        </div>
      )}
    </div>
  );
};
