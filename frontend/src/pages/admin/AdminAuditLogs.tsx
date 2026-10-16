import React, { useEffect, useState, useCallback } from 'react';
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
import { AuditLog, AuditAction } from '../../types/admin';

const getActionIcon = (action: AuditAction) => {
  switch (action) {
    case 'LOGIN_SUCCESS':
      return <Lock className="w-3.5 h-3.5 text-emerald-400" />;
    case 'LOGIN_FAIL':
      return <AlertOctagon className="w-3.5 h-3.5 text-red-400" />;
    case 'RESET_PASSWORD':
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
      return <Shield className="w-3.5 h-3.5 text-amber-400" />;
    case 'UPLOAD_DOCUMENT':
      return <FileText className="w-3.5 h-3.5 text-blue-400" />;
    case 'DELETE_DOCUMENT':
      return <Trash2 className="w-3.5 h-3.5 text-red-400" />;
    case 'CITATION_OVERRIDE':
      return <Edit3 className="w-3.5 h-3.5 text-amber-400" />;
    case 'CHANGE_SETTINGS':
      return <Settings className="w-3.5 h-3.5 text-purple-400" />;
    default:
      return <ScrollText className="w-3.5 h-3.5 text-zinc-400" />;
  }
};

export const AdminAuditLogs: React.FC = () => {
  const [logs, setLogs] = useState<AuditLog[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [actionFilter, setActionFilter] = useState<string>('all');
  const [page, setPage] = useState(1);
  const [pageSize] = useState(15);
  const [total, setTotal] = useState(0);
  const [totalPages, setTotalPages] = useState(1);

  const fetchLogs = useCallback(async () => {
    setLoading(true);
    try {
      const res = await adminApi.getAuditLogs({
        search: search.trim() || undefined,
        action: actionFilter !== 'all' ? actionFilter : undefined,
        page,
        pageSize,
      });
      setLogs(res.items);
      setTotal(res.total);
      setTotalPages(res.totalPages);
    } catch {
      setLogs([]);
    } finally {
      setLoading(false);
    }
  }, [search, actionFilter, page, pageSize]);

  useEffect(() => {
    fetchLogs();
  }, [fetchLogs]);

  const handleExportCSV = () => {
    if (logs.length === 0) return;
    const headers = ['ID', 'Action', 'Actor', 'Target', 'Detail', 'IP', 'Timestamp'];
    const rows = logs.map((l) => [
      l.id,
      l.action,
      `"${l.userName || 'System'}"`,
      `"${l.targetLabel || ''}"`,
      `"${(l.detail || '').replace(/"/g, '""')}"`,
      l.ip || '',
      l.createdAt,
    ]);
    const csvContent = 'data:text/csv;charset=utf-8,' + [headers.join(','), ...rows.map((e) => e.join(','))].join('\n');
    const encodedUri = encodeURI(csvContent);
    const link = document.createElement('a');
    link.setAttribute('href', encodedUri);
    link.setAttribute('download', `audit_logs_${new Date().toISOString().slice(0, 10)}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-xl font-semibold tracking-tight" style={{ color: 'var(--text-primary)' }}>
            System Audit & Compliance Logs
          </h1>
          <p className="text-xs mt-0.5" style={{ color: 'var(--text-muted)' }}>
            Immutable chronological record of administrative actions, user authentication, and data modifications.
          </p>
        </div>

        <button
          onClick={handleExportCSV}
          disabled={logs.length === 0}
          className="px-3 py-1.5 rounded-lg text-xs font-medium flex items-center gap-1.5 border transition-all hover:opacity-90"
          style={{
            background: 'var(--bg-card)',
            borderColor: 'var(--border-default)',
            color: 'var(--text-primary)',
          }}
        >
          <Download className="w-3.5 h-3.5" />
          <span>Export CSV</span>
        </button>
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
          <Search className="w-3.5 h-3.5 absolute left-3 top-2.5 text-zinc-500" />
          <input
            type="text"
            placeholder="Search actor, target, IP address…"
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
          <div className="flex items-center gap-1.5 text-xs text-zinc-400">
            <Filter className="w-3.5 h-3.5" />
            <span>Action:</span>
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
            <option value="all">All Actions</option>
            <option value="LOGIN_SUCCESS">Login Success</option>
            <option value="LOGIN_FAIL">Login Failure</option>
            <option value="UPLOAD_DOCUMENT">Upload Document</option>
            <option value="DELETE_DOCUMENT">Delete Document</option>
            <option value="LOCK_USER">Lock User</option>
            <option value="UNLOCK_USER">Unlock User</option>
            <option value="CITATION_OVERRIDE">Citation Override</option>
            <option value="CHANGE_SETTINGS">Change Settings</option>
            <option value="RESET_PASSWORD">Reset Password</option>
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
        {loading ? (
          <div className="flex flex-col items-center justify-center p-12 gap-3">
            <div
              className="w-7 h-7 rounded-full border-2 border-t-transparent animate-spin"
              style={{ borderColor: 'var(--admin-accent-border)', borderTopColor: 'var(--admin-accent)' }}
            />
            <p className="text-xs" style={{ color: 'var(--text-muted)' }}>
              Loading audit records…
            </p>
          </div>
        ) : logs.length === 0 ? (
          <div className="p-12 text-center text-xs" style={{ color: 'var(--text-muted)' }}>
            No audit records found matching your filters.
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
                  <th className="py-2.5 px-4 w-12 text-center">Type</th>
                  <th className="py-2.5 px-3">Action</th>
                  <th className="py-2.5 px-3">Actor</th>
                  <th className="py-2.5 px-3">Target Object</th>
                  <th className="py-2.5 px-3">Details & Notes</th>
                  <th className="py-2.5 px-3">Client IP</th>
                  <th className="py-2.5 px-3 text-right">Timestamp</th>
                </tr>
              </thead>
              <tbody className="divide-y" style={{ borderColor: 'var(--border-subtle)' }}>
                {logs.map((log) => (
                  <tr
                    key={log.id}
                    className="hover:bg-white/[0.02] transition-colors"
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
                        {log.userName || 'System / Automated'}
                      </span>
                      {log.userId && (
                        <span className="font-mono text-3xs text-zinc-500">ID: {log.userId}</span>
                      )}
                    </td>

                    <td className="py-3 px-3">
                      <span className="font-medium text-xs text-zinc-300 block truncate max-w-[180px]">
                        {log.targetLabel || '—'}
                      </span>
                      {log.targetType && (
                        <span className="font-mono text-3xs text-zinc-500 uppercase">{log.targetType}</span>
                      )}
                    </td>

                    <td className="py-3 px-3 max-w-xs">
                      <p className="line-clamp-2 text-2xs" style={{ color: 'var(--text-muted)' }}>
                        {log.detail || '—'}
                      </p>
                    </td>

                    <td className="py-3 px-3 font-mono text-2xs text-zinc-400">
                      {log.ip || '127.0.0.1'}
                    </td>

                    <td className="py-3 px-3 text-right font-mono text-2xs text-zinc-400 whitespace-nowrap">
                      {new Date(log.createdAt).toLocaleString()}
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
            Showing <strong>{logs.length}</strong> of <strong>{total}</strong> records (Page {page} of {totalPages})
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
