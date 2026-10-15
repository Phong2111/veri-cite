import React, { useEffect, useState, useCallback } from 'react';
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
  Download,
} from 'lucide-react';
import { adminApi } from '../../services/adminApi';
import { AdminDocumentItem } from '../../types/admin';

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
      {status.charAt(0) + status.slice(1).toLowerCase()}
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
  const [docs, setDocs] = useState<AdminDocumentItem[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState('all');
  const [loading, setLoading] = useState(true);
  const [selected, setSelected] = useState<Set<string>>(new Set());
  const [deleteDoc, setDeleteDoc] = useState<AdminDocumentItem | null>(null);
  const [assignDoc, setAssignDoc] = useState<AdminDocumentItem | null>(null);
  const [newOwnerId, setNewOwnerId] = useState('');
  const [toast, setToast] = useState('');
  const PAGE_SIZE = 8;

  const showToast = (msg: string) => {
    setToast(msg);
    setTimeout(() => setToast(''), 3000);
  };

  const load = useCallback(() => {
    setLoading(true);
    adminApi
      .getDocuments({
        search: search || undefined,
        status: statusFilter as 'COMPLETED' | 'PROCESSING' | 'FAILED' | 'all',
        page,
        pageSize: PAGE_SIZE,
      })
      .then((r) => {
        setDocs(r.items);
        setTotal(r.total);
        setSelected(new Set());
      })
      .finally(() => setLoading(false));
  }, [search, statusFilter, page]);

  useEffect(() => { load(); }, [load]);
  useEffect(() => { setPage(1); }, [search, statusFilter]);

  const orphanCount = docs.filter((d) => !d.owner).length;
  const totalPages = Math.ceil(total / PAGE_SIZE);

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
    await adminApi.deleteDocument(deleteDoc.id);
    setDeleteDoc(null);
    showToast('Document deleted');
    load();
  };

  const handleBulkDelete = async () => {
    await Promise.all([...selected].map((id) => adminApi.deleteDocument(id)));
    setSelected(new Set());
    showToast(`${selected.size} documents deleted`);
    load();
  };

  const handleAssign = async () => {
    if (!assignDoc || !newOwnerId.trim()) return;
    await adminApi.assignDocumentOwner(assignDoc.id, newOwnerId.trim());
    setAssignDoc(null);
    setNewOwnerId('');
    showToast('Owner assigned');
    load();
  };

  return (
    <div className="space-y-5">
      {/* Header */}
      <div className="flex items-end justify-between gap-4">
        <div>
          <p className="text-xs font-medium mb-0.5" style={{ color: 'var(--admin-accent-muted)' }}>Management</p>
          <h1 className="text-2xl font-semibold tracking-tight" style={{ color: 'var(--text-primary)' }}>Documents</h1>
        </div>
        {selected.size > 0 && (
          <button
            onClick={handleBulkDelete}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium transition-all"
            style={{ background: 'var(--status-hallucinated-bg)', border: '1px solid var(--status-hallucinated-border)', color: 'var(--status-hallucinated)' }}
          >
            <Trash2 className="w-3.5 h-3.5" />
            Delete {selected.size} selected
          </button>
        )}
      </div>

      {/* Orphan banner */}
      {orphanCount > 0 && (
        <div
          className="flex items-center gap-3 rounded-xl px-4 py-3"
          style={{ background: 'var(--status-suspicious-bg)', border: '1px solid var(--status-suspicious-border)' }}
        >
          <AlertTriangle className="w-4 h-4 flex-shrink-0" style={{ color: 'var(--status-suspicious)' }} />
          <p className="text-xs flex-1" style={{ color: 'var(--text-secondary)' }}>
            <strong>{orphanCount}</strong> orphan document{orphanCount > 1 ? 's' : ''} have no owner.
            Use the <strong>Assign Owner</strong> action on each row to re-assign them.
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
            placeholder="Search by filename…"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full pl-8 pr-3 py-1.5 rounded-lg text-xs"
            style={inputStyle}
          />
        </div>
        <select
          id="doc-status-filter"
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          className="px-2.5 py-1.5 rounded-lg text-xs"
          style={{ ...inputStyle, width: 'auto', cursor: 'pointer' }}
        >
          <option value="all">All Statuses</option>
          <option value="COMPLETED">Completed</option>
          <option value="PROCESSING">Processing</option>
          <option value="FAILED">Failed</option>
        </select>
        <span className="text-xs ml-auto" style={{ color: 'var(--text-muted)' }}>{total} documents</span>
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
              {['Filename', 'Owner', 'Status', 'Citations', 'Integrity', 'Date', ''].map((h) => (
                <th key={h} className="px-4 py-2.5 text-left font-medium" style={{ color: 'var(--text-muted)' }}>{h}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {loading ? (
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
                  <p className="text-xs" style={{ color: 'var(--text-muted)' }}>No documents found</p>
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
                        Orphan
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
                    {new Date(doc.uploadDate).toLocaleDateString('en-GB', { day: '2-digit', month: 'short', year: 'numeric' })}
                  </td>
                  <td className="px-4 py-3">
                    <div className="flex items-center gap-1 justify-end">
                      {!doc.owner && (
                        <button
                          title="Assign owner"
                          onClick={() => { setAssignDoc(doc); setNewOwnerId(''); }}
                          className="p-1.5 rounded-md transition-colors"
                          style={{ color: 'var(--status-suspicious)' }}
                        >
                          <UserCheck className="w-3.5 h-3.5" />
                        </button>
                      )}
                      <button
                        title="Export PDF (requires backend)"
                        className="p-1.5 rounded-md transition-colors disabled:opacity-30"
                        style={{ color: 'var(--text-muted)' }}
                        disabled
                      >
                        <Download className="w-3.5 h-3.5" />
                      </button>
                      <button
                        title="Delete document"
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
          <p className="text-xs" style={{ color: 'var(--text-muted)' }}>Page {page} of {totalPages}</p>
          <div className="flex items-center gap-1">
            <button onClick={() => setPage((p) => Math.max(1, p - 1))} disabled={page === 1} className="p-1.5 rounded-md transition-colors disabled:opacity-30" style={{ color: 'var(--text-secondary)', border: '1px solid var(--border-default)' }}>
              <ChevronLeft className="w-3.5 h-3.5" />
            </button>
            {[...Array(totalPages)].map((_, i) => (
              <button key={i} onClick={() => setPage(i + 1)} className="w-7 h-7 rounded-md text-xs transition-all"
                style={page === i + 1 ? { background: 'var(--admin-accent-bg)', border: '1px solid var(--admin-accent-border)', color: 'var(--admin-accent-text)', fontWeight: 600 } : { color: 'var(--text-secondary)', border: '1px solid var(--border-subtle)' }}>
                {i + 1}
              </button>
            ))}
            <button onClick={() => setPage((p) => Math.min(totalPages, p + 1))} disabled={page === totalPages} className="p-1.5 rounded-md transition-colors disabled:opacity-30" style={{ color: 'var(--text-secondary)', border: '1px solid var(--border-default)' }}>
              <ChevronRight className="w-3.5 h-3.5" />
            </button>
          </div>
        </div>
      )}

      {/* Delete confirm */}
      {deleteDoc && (
        <Modal title="Delete Document" onClose={() => setDeleteDoc(null)}>
          <div className="space-y-4">
            <div className="flex items-center gap-3 p-3 rounded-lg" style={{ background: 'var(--status-hallucinated-bg)', border: '1px solid var(--status-hallucinated-border)' }}>
              <AlertTriangle className="w-4 h-4 flex-shrink-0" style={{ color: 'var(--status-hallucinated)' }} />
              <p className="text-xs" style={{ color: 'var(--text-secondary)' }}>
                Delete <strong>{deleteDoc.filename}</strong> and all associated reports? This cannot be undone.
              </p>
            </div>
            <div className="flex justify-end gap-2">
              <button onClick={() => setDeleteDoc(null)} className="px-3 py-1.5 rounded-lg text-xs" style={{ background: 'var(--bg-card)', border: '1px solid var(--border-default)', color: 'var(--text-secondary)' }}>Cancel</button>
              <button onClick={handleDelete} className="px-3 py-1.5 rounded-lg text-xs font-medium" style={{ background: 'var(--status-hallucinated-bg)', border: '1px solid var(--status-hallucinated-border)', color: 'var(--status-hallucinated)' }}>Delete</button>
            </div>
          </div>
        </Modal>
      )}

      {/* Assign owner */}
      {assignDoc && (
        <Modal title="Assign Owner" onClose={() => setAssignDoc(null)}>
          <div className="space-y-4">
            <p className="text-xs" style={{ color: 'var(--text-secondary)' }}>
              Assign <strong>{assignDoc.filename}</strong> to a user by entering their User ID.
            </p>
            <input
              placeholder="User ID (e.g. usr-2)"
              value={newOwnerId}
              onChange={(e) => setNewOwnerId(e.target.value)}
              className="w-full px-3 py-1.5 rounded-lg text-xs"
              style={inputStyle}
            />
            <div className="flex justify-end gap-2">
              <button onClick={() => setAssignDoc(null)} className="px-3 py-1.5 rounded-lg text-xs" style={{ background: 'var(--bg-card)', border: '1px solid var(--border-default)', color: 'var(--text-secondary)' }}>Cancel</button>
              <button onClick={handleAssign} className="px-3 py-1.5 rounded-lg text-xs font-medium" style={{ background: 'var(--admin-accent-bg)', border: '1px solid var(--admin-accent-border)', color: 'var(--admin-accent-text)' }}>Assign</button>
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
