import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Search,
  Plus,
  ChevronLeft,
  ChevronRight,
  Lock,
  Unlock,
  Trash2,
  KeyRound,
  Pencil,
  X,
  Check,
  AlertTriangle,
  User as UserIcon,
  Eye,
} from 'lucide-react';
import { adminApi } from '../../services/adminApi';
import { useLiveData } from '../../hooks/useLiveData';
import { RefreshControl } from '../../components/ui/RefreshControl';
import { AdminUser, UserRole, UserStatus } from '../../types/admin';
import { useLanguage } from '../../contexts/LanguageContext';
import { roleLabel } from '../../i18n';

// ─── Role Badge ─────────────────────────────────────────────────────────────────
const RoleBadge: React.FC<{ role: UserRole }> = ({ role }) => {
  const { lang } = useLanguage();
  const styles: Record<UserRole, { bg: string; color: string; border: string }> = {
    admin: {
      bg: 'var(--admin-accent-bg)',
      color: 'var(--admin-accent-text)',
      border: 'var(--admin-accent-border)',
    },
    lecturer: {
      bg: 'rgba(59,130,246,0.08)',
      color: '#60a5fa',
      border: 'rgba(59,130,246,0.22)',
    },
    student: {
      bg: 'rgba(255,255,255,0.04)',
      color: 'var(--text-secondary)',
      border: 'var(--border-default)',
    },
  };
  const s = styles[role];
  return (
    <span
      className="text-2xs font-medium px-1.5 py-0.5 rounded-full"
      style={{ background: s.bg, color: s.color, border: `1px solid ${s.border}` }}
    >
      {roleLabel(lang, role)}
    </span>
  );
};

// ─── Status Badge ───────────────────────────────────────────────────────────────
const StatusBadge: React.FC<{ status: UserStatus }> = ({ status }) => {
  const { t } = useLanguage();
  return (
    <span
      className="text-2xs font-medium px-1.5 py-0.5 rounded-full"
      style={
        status === 'active'
          ? {
              background: 'var(--status-verified-bg)',
              color: 'var(--status-verified)',
              border: '1px solid var(--status-verified-border)',
            }
          : {
              background: 'var(--status-hallucinated-bg)',
              color: 'var(--status-hallucinated)',
              border: '1px solid var(--status-hallucinated-border)',
            }
      }
    >
      {status === 'active' ? t('userStatus.active') : t('userStatus.locked')}
    </span>
  );
};

// ─── Avatar ─────────────────────────────────────────────────────────────────────
const Avatar: React.FC<{ user: AdminUser }> = ({ user }) =>
  user.avatar ? (
    <img
      src={user.avatar}
      alt={user.name}
      className="w-7 h-7 rounded-full object-cover flex-shrink-0"
      style={{ border: '1px solid var(--border-subtle)' }}
    />
  ) : (
    <div
      className="w-7 h-7 rounded-full flex items-center justify-center flex-shrink-0 text-xs font-semibold"
      style={{
        background: 'var(--bg-elevated)',
        border: '1px solid var(--border-default)',
        color: 'var(--text-secondary)',
      }}
    >
      {user.name.charAt(0)}
    </div>
  );

// ─── Modal wrapper ──────────────────────────────────────────────────────────────
const Modal: React.FC<{ title: string; onClose: () => void; children: React.ReactNode }> = ({
  title,
  onClose,
  children,
}) => (
  <div
    className="fixed inset-0 z-50 flex items-center justify-center p-4"
    style={{ background: 'rgba(0,0,0,0.7)' }}
    onClick={(e) => e.target === e.currentTarget && onClose()}
  >
    <div
      className="w-full max-w-md rounded-xl p-6"
      style={{ background: 'var(--bg-elevated)', border: '1px solid var(--border-default)' }}
    >
      <div className="flex items-center justify-between mb-5">
        <h3 className="text-sm font-semibold" style={{ color: 'var(--text-primary)' }}>
          {title}
        </h3>
        <button onClick={onClose} style={{ color: 'var(--text-muted)' }}>
          <X className="w-4 h-4" />
        </button>
      </div>
      {children}
    </div>
  </div>
);

// ─── Form field ─────────────────────────────────────────────────────────────────
const Field: React.FC<{
  label: string;
  children: React.ReactNode;
}> = ({ label, children }) => (
  <div className="flex flex-col gap-1.5">
    <label className="text-xs font-medium" style={{ color: 'var(--text-secondary)' }}>
      {label}
    </label>
    {children}
  </div>
);

const inputStyle: React.CSSProperties = {
  background: 'var(--bg-card)',
  border: '1px solid var(--border-default)',
  color: 'var(--text-primary)',
  borderRadius: '0.5rem',
  padding: '0.375rem 0.625rem',
  fontSize: '0.75rem',
  width: '100%',
  outline: 'none',
};

// ─── Main Component ─────────────────────────────────────────────────────────────
export const AdminUsers: React.FC = () => {
  const { lang, t } = useLanguage();
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState('');
  const [debouncedSearch, setDebouncedSearch] = useState('');
  const [roleFilter, setRoleFilter] = useState<string>('all');
  const [statusFilter, setStatusFilter] = useState<string>('all');
  const [currentAdminId, setCurrentAdminId] = useState('');

  // Modals
  const [createOpen, setCreateOpen] = useState(false);
  const [editUser, setEditUser] = useState<AdminUser | null>(null);
  const [deleteUser, setDeleteUser] = useState<AdminUser | null>(null);
  const [transferTo, setTransferTo] = useState('');
  const [transferCandidates, setTransferCandidates] = useState<AdminUser[]>([]);
  const [resetUser, setResetUser] = useState<AdminUser | null>(null);
  const [tempPassword, setTempPassword] = useState('');
  const [toast, setToast] = useState('');
  const [busy, setBusy] = useState(false);

  // Create form state
  const [form, setForm] = useState({
    name: '',
    email: '',
    password: '',
    role: 'student',
    department: 'Faculty of Information Technology',
  });

  const PAGE_SIZE = 8;

  const showToast = (msg: string) => {
    setToast(msg);
    setTimeout(() => setToast(''), 3500);
  };

  const { data, error, loading, refreshing, lastUpdated, refresh } = useLiveData(
    (signal) =>
      adminApi.getUsers(
        {
          search: debouncedSearch || undefined,
          role: roleFilter as UserRole | 'all',
          status: statusFilter as UserStatus | 'all',
          page,
          pageSize: PAGE_SIZE,
        },
        signal,
      ),
    [debouncedSearch, roleFilter, statusFilter, page],
    { intervalMs: 15000, topics: ['users'] },
  );
  const users = data?.items ?? [];
  const total = data?.total ?? 0;
  const load = refresh;

  // Current admin identity (real, from the JWT) — used to block self-lock / self-delete
  useEffect(() => {
    adminApi.getMe().then((u) => setCurrentAdminId(u.id)).catch(() => {});
  }, []);

  // Debounce search input
  useEffect(() => {
    const t = setTimeout(() => {
      setDebouncedSearch(search.trim());
      setPage(1);
    }, 300);
    return () => clearTimeout(t);
  }, [search]);

  // Clamp page when the list shrinks (e.g. after delete / live update)
  useEffect(() => {
    if (data && data.totalPages > 0 && page > data.totalPages) setPage(data.totalPages);
  }, [data, page]);

  // Load other users as document-transfer targets when the delete modal opens
  useEffect(() => {
    if (!deleteUser) return;
    setTransferTo('');
    adminApi
      .getUsers({ pageSize: 100 })
      .then((r) => setTransferCandidates(r.items.filter((u) => u.id !== deleteUser.id)))
      .catch(() => setTransferCandidates([]));
  }, [deleteUser]);

  /** Run an async admin action with busy state, error toast and refresh. */
  const run = async (fn: () => Promise<unknown>, okMsg: string): Promise<boolean> => {
    setBusy(true);
    try {
      await fn();
      showToast(okMsg);
      await load();
      return true;
    } catch (e: any) {
      showToast(`⚠️ ${e?.message || 'Action failed'}`);
      return false;
    } finally {
      setBusy(false);
    }
  };

  const handleToggleLock = async (user: AdminUser) => {
    if (user.id === currentAdminId) {
      showToast(`⚠️ ${t('admin.users.cannotSelfLock')}`);
      return;
    }
    await run(
      () => adminApi.updateUser(user.id, { status: user.status === 'active' ? 'locked' : 'active' }),
      user.status === 'active'
        ? t('admin.users.lockedToast', { name: user.name })
        : t('admin.users.unlockedToast', { name: user.name }),
    );
  };

  const handleDelete = async () => {
    if (!deleteUser) return;
    const target = deleteUser;
    const ok = await run(
      () => adminApi.deleteUser(target.id, transferTo || undefined),
      t('admin.users.deletedToast', { name: target.name }),
    );
    if (ok) setDeleteUser(null);
  };

  const handleResetPassword = async () => {
    if (!resetUser) return;
    setBusy(true);
    try {
      const { tempPassword: tp } = await adminApi.resetUserPassword(resetUser.id);
      setTempPassword(tp);
    } catch (e: any) {
      showToast(`⚠️ ${e?.message || 'Reset failed'}`);
    } finally {
      setBusy(false);
    }
  };

  const handleCreate = async () => {
    if (!form.name.trim() || !form.email.trim() || form.password.length < 6) {
      showToast(`⚠️ ${t('admin.users.createValidation')}`);
      return;
    }
    const ok = await run(() => adminApi.createUser(form), t('admin.users.createdToast'));
    if (ok) {
      setCreateOpen(false);
      setForm({ name: '', email: '', password: '', role: 'student', department: 'Faculty of Information Technology' });
    }
  };

  const handleEditSave = async () => {
    if (!editUser) return;
    if (editUser.id === currentAdminId && editUser.role !== 'admin') {
      showToast(`⚠️ ${t('admin.users.cannotSelfDemote')}`);
      return;
    }
    const target = editUser;
    const ok = await run(
      () => adminApi.updateUser(target.id, { name: target.name, department: target.department, role: target.role }),
      t('admin.users.updatedToast'),
    );
    if (ok) setEditUser(null);
  };

  const totalPages = Math.ceil(total / PAGE_SIZE);
  // Windowed page numbers: first, last, and neighbours of the current page
  const pageNumbers = Array.from({ length: totalPages }, (_, i) => i + 1).filter(
    (n) => n === 1 || n === totalPages || Math.abs(n - page) <= 1,
  );

  return (
    <div className="space-y-5">
      {/* Header */}
      <div className="flex items-end justify-between gap-4">
        <div>
          <p className="text-xs font-medium mb-0.5" style={{ color: 'var(--admin-accent-muted)' }}>
            {t('admin.users.eyebrow')}
          </p>
          <h1 className="text-2xl font-semibold tracking-tight" style={{ color: 'var(--text-primary)' }}>
            {t('admin.users.title')}
          </h1>
        </div>
        <div className="flex items-center gap-3">
          <RefreshControl
            refreshing={refreshing}
            lastUpdated={lastUpdated}
            onRefresh={refresh}
            error={error}
            intervalSec={15}
          />
          <button
            id="create-user-btn"
            onClick={() => setCreateOpen(true)}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium transition-all"
            style={{
              background: 'var(--admin-accent-bg)',
              border: '1px solid var(--admin-accent-border)',
              color: 'var(--admin-accent-text)',
            }}
          >
            <Plus className="w-3.5 h-3.5" />
            {t('admin.users.createBtn')}
          </button>
        </div>
      </div>

      {error && !data && (
        <p className="text-xs" style={{ color: 'var(--status-hallucinated)' }}>
          ⚠️ {error}
        </p>
      )}

      {/* Filters */}
      <div
        className="rounded-xl p-4 flex flex-wrap gap-3 items-center"
        style={{ background: 'var(--bg-card)', border: '1px solid var(--border-default)' }}
      >
        <div className="relative flex-1 min-w-48">
          <Search className="absolute left-2.5 top-1/2 -translate-y-1/2 w-3.5 h-3.5" style={{ color: 'var(--text-muted)' }} />
          <input
            id="user-search"
            type="text"
            placeholder={t('admin.users.searchPlaceholder')}
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full pl-8 pr-3 py-1.5 rounded-lg text-xs"
            style={inputStyle}
          />
        </div>
        <select
          id="user-role-filter"
          value={roleFilter}
          onChange={(e) => { setRoleFilter(e.target.value); setPage(1); }}
          className="px-2.5 py-1.5 rounded-lg text-xs"
          style={{ ...inputStyle, width: 'auto', cursor: 'pointer' }}
        >
          <option value="all">{t('admin.users.allRoles')}</option>
          <option value="admin">{t('role.admin')}</option>
          <option value="lecturer">{t('role.lecturer')}</option>
          <option value="student">{t('role.student')}</option>
        </select>
        <select
          id="user-status-filter"
          value={statusFilter}
          onChange={(e) => { setStatusFilter(e.target.value); setPage(1); }}
          className="px-2.5 py-1.5 rounded-lg text-xs"
          style={{ ...inputStyle, width: 'auto', cursor: 'pointer' }}
        >
          <option value="all">{t('admin.users.allStatuses')}</option>
          <option value="active">{t('userStatus.active')}</option>
          <option value="locked">{t('userStatus.locked')}</option>
        </select>
        <span className="text-xs ml-auto" style={{ color: 'var(--text-muted)' }}>
          {t('admin.users.count', { n: total })}
        </span>
      </div>

      {/* Table */}
      <div
        className="rounded-xl overflow-hidden"
        style={{ border: '1px solid var(--border-default)' }}
      >
        <table className="w-full text-xs">
          <thead>
            <tr style={{ background: 'var(--bg-elevated)', borderBottom: '1px solid var(--border-subtle)' }}>
              {[
                t('admin.users.col.user'),
                t('admin.users.col.email'),
                t('admin.users.col.role'),
                t('admin.users.col.status'),
                t('admin.users.col.lastLogin'),
                t('admin.users.col.docs'),
                '',
              ].map((h, idx) => (
                <th
                  key={idx}
                  className="px-4 py-2.5 text-left font-medium"
                  style={{ color: 'var(--text-muted)' }}
                >
                  {h}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {loading ? (
              [...Array(4)].map((_, i) => (
                <tr key={i} style={{ borderBottom: '1px solid var(--border-subtle)' }}>
                  {[...Array(7)].map((__, j) => (
                    <td key={j} className="px-4 py-3">
                      <div
                        className="h-3 rounded animate-pulse"
                        style={{ background: 'var(--bg-elevated)', width: j === 0 ? '80%' : '60%' }}
                      />
                    </td>
                  ))}
                </tr>
              ))
            ) : users.length === 0 ? (
              <tr>
                <td colSpan={7} className="text-center py-12">
                  <UserIcon className="w-8 h-8 mx-auto mb-2" style={{ color: 'var(--text-xmuted)' }} />
                  <p className="text-xs" style={{ color: 'var(--text-muted)' }}>
                    {t('admin.users.empty')}
                  </p>
                </td>
              </tr>
            ) : (
              users.map((user, i) => (
                <tr
                  key={user.id}
                  style={{
                    background: i % 2 === 0 ? 'var(--bg-card)' : 'var(--bg-surface)',
                    borderBottom: '1px solid var(--border-subtle)',
                  }}
                >
                  <td className="px-4 py-3">
                    <Link
                      to={`/admin/users/${user.id}`}
                      className="flex items-center gap-2.5 group"
                    >
                      <Avatar user={user} />
                      <div>
                        <p className="font-medium group-hover:underline" style={{ color: 'var(--text-primary)' }}>
                          {user.name}
                        </p>
                        <p className="text-2xs" style={{ color: 'var(--text-xmuted)' }}>
                          {user.department}
                        </p>
                      </div>
                    </Link>
                  </td>
                  <td className="px-4 py-3" style={{ color: 'var(--text-secondary)' }}>
                    {user.email}
                  </td>
                  <td className="px-4 py-3">
                    <RoleBadge role={user.role} />
                  </td>
                  <td className="px-4 py-3">
                    <StatusBadge status={user.status} />
                  </td>
                  <td className="px-4 py-3" style={{ color: 'var(--text-muted)' }}>
                    {user.lastLogin
                      ? new Date(user.lastLogin).toLocaleDateString(lang === 'vi' ? 'vi-VN' : 'en-GB', {
                          day: '2-digit',
                          month: 'short',
                          year: 'numeric',
                        })
                      : '—'}
                  </td>
                  <td className="px-4 py-3 tabular-nums" style={{ color: 'var(--text-secondary)' }}>
                    {user.documentCount}
                  </td>
                  <td className="px-4 py-3">
                    <div className="flex items-center gap-1 justify-end">
                      <Link
                        to={`/admin/users/${user.id}`}
                        title={t('admin.users.viewDetails')}
                        className="p-1.5 rounded-md transition-colors"
                        style={{ color: 'var(--text-muted)' }}
                        onMouseEnter={(e) => (e.currentTarget.style.color = 'var(--admin-accent-text)')}
                        onMouseLeave={(e) => (e.currentTarget.style.color = 'var(--text-muted)')}
                      >
                        <Eye className="w-3.5 h-3.5" />
                      </Link>
                      <button
                        title={t('admin.users.editUser')}
                        onClick={() => setEditUser({ ...user })}
                        className="p-1.5 rounded-md transition-colors"
                        style={{ color: 'var(--text-muted)' }}
                        onMouseEnter={(e) => (e.currentTarget.style.color = 'var(--text-primary)')}
                        onMouseLeave={(e) => (e.currentTarget.style.color = 'var(--text-muted)')}
                      >
                        <Pencil className="w-3.5 h-3.5" />
                      </button>
                      <button
                        title={user.status === 'active' ? t('admin.users.lockAccount') : t('admin.users.unlockAccount')}
                        onClick={() => handleToggleLock(user)}
                        disabled={user.id === currentAdminId}
                        className="p-1.5 rounded-md transition-colors disabled:opacity-30"
                        style={{ color: user.status === 'active' ? 'var(--status-suspicious)' : 'var(--status-verified)' }}
                      >
                        {user.status === 'active' ? <Lock className="w-3.5 h-3.5" /> : <Unlock className="w-3.5 h-3.5" />}
                      </button>
                      <button
                        title={t('admin.users.resetPassword')}
                        onClick={() => { setResetUser(user); setTempPassword(''); }}
                        className="p-1.5 rounded-md transition-colors"
                        style={{ color: 'var(--text-muted)' }}
                        onMouseEnter={(e) => (e.currentTarget.style.color = 'var(--text-primary)')}
                        onMouseLeave={(e) => (e.currentTarget.style.color = 'var(--text-muted)')}
                      >
                        <KeyRound className="w-3.5 h-3.5" />
                      </button>
                      <button
                        title={t('admin.users.deleteUser')}
                        onClick={() => setDeleteUser(user)}
                        disabled={user.id === currentAdminId}
                        className="p-1.5 rounded-md transition-colors disabled:opacity-30"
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
          <p className="text-xs" style={{ color: 'var(--text-muted)' }}>
            {t('common.pageOf', { page, total: totalPages })}
          </p>
          <div className="flex items-center gap-1">
            <button
              onClick={() => setPage((p) => Math.max(1, p - 1))}
              disabled={page === 1}
              className="p-1.5 rounded-md transition-colors disabled:opacity-30"
              style={{ color: 'var(--text-secondary)', border: '1px solid var(--border-default)' }}
            >
              <ChevronLeft className="w-3.5 h-3.5" />
            </button>
            {pageNumbers.map((n, idx) => (
              <React.Fragment key={n}>
                {idx > 0 && n - pageNumbers[idx - 1] > 1 && (
                  <span className="text-xs px-1" style={{ color: 'var(--text-muted)' }}>…</span>
                )}
                <button
                  onClick={() => setPage(n)}
                  className="w-7 h-7 rounded-md text-xs transition-all"
                  style={
                    page === n
                      ? {
                          background: 'var(--admin-accent-bg)',
                          border: '1px solid var(--admin-accent-border)',
                          color: 'var(--admin-accent-text)',
                          fontWeight: 600,
                        }
                      : {
                          color: 'var(--text-secondary)',
                          border: '1px solid var(--border-subtle)',
                        }
                  }
                >
                  {n}
                </button>
              </React.Fragment>
            ))}
            <button
              onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
              disabled={page === totalPages}
              className="p-1.5 rounded-md transition-colors disabled:opacity-30"
              style={{ color: 'var(--text-secondary)', border: '1px solid var(--border-default)' }}
            >
              <ChevronRight className="w-3.5 h-3.5" />
            </button>
          </div>
        </div>
      )}

      {/* ── Modals ── */}

      {/* Create user */}
      {createOpen && (
        <Modal title={t('admin.users.createModalTitle')} onClose={() => setCreateOpen(false)}>
          <div className="space-y-3">
            <Field label={t('settings.profile.fullName')}>
              <input style={inputStyle} value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} placeholder="Nguyen Van A" />
            </Field>
            <Field label={t('settings.profile.email')}>
              <input style={inputStyle} type="email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} placeholder="user@university.edu" />
            </Field>
            <Field label={t('auth.login.password')}>
              <input style={inputStyle} type="password" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} placeholder="••••••••" />
            </Field>
            <Field label={t('settings.profile.department')}>
              <input style={inputStyle} value={form.department} onChange={(e) => setForm({ ...form, department: e.target.value })} placeholder={t('settings.profile.deptPlaceholder')} />
            </Field>
            <Field label={t('admin.users.col.role')}>
              <select style={{ ...inputStyle, cursor: 'pointer' }} value={form.role} onChange={(e) => setForm({ ...form, role: e.target.value })}>
                <option value="student">{t('role.student')}</option>
                <option value="lecturer">{t('role.lecturer')}</option>
                <option value="admin">{t('role.admin')}</option>
              </select>
            </Field>
            <div className="flex justify-end gap-2 pt-2">
              <button
                onClick={() => setCreateOpen(false)}
                className="px-3 py-1.5 rounded-lg text-xs"
                style={{ background: 'var(--bg-card)', border: '1px solid var(--border-default)', color: 'var(--text-secondary)' }}
              >
                {t('common.cancel')}
              </button>
              <button
                onClick={handleCreate}
                disabled={busy}
                className="px-3 py-1.5 rounded-lg text-xs font-medium disabled:opacity-50"
                style={{ background: 'var(--admin-accent-bg)', border: '1px solid var(--admin-accent-border)', color: 'var(--admin-accent-text)' }}
              >
                {busy ? t('admin.users.creating') : t('admin.users.createAction')}
              </button>
            </div>
          </div>
        </Modal>
      )}

      {/* Edit user */}
      {editUser && (
        <Modal title={t('admin.users.editUser')} onClose={() => setEditUser(null)}>
          <div className="space-y-3">
            <Field label={t('settings.profile.fullName')}>
              <input style={inputStyle} value={editUser.name} onChange={(e) => setEditUser({ ...editUser, name: e.target.value })} />
            </Field>
            <Field label={t('settings.profile.department')}>
              <input style={inputStyle} value={editUser.department} onChange={(e) => setEditUser({ ...editUser, department: e.target.value })} />
            </Field>
            <Field label={t('admin.users.col.role')}>
              <select
                style={{ ...inputStyle, cursor: 'pointer' }}
                value={editUser.role}
                onChange={(e) => setEditUser({ ...editUser, role: e.target.value as UserRole })}
                disabled={editUser.id === currentAdminId}
              >
                <option value="student">{t('role.student')}</option>
                <option value="lecturer">{t('role.lecturer')}</option>
                <option value="admin">{t('role.admin')}</option>
              </select>
            </Field>
            {editUser.id === currentAdminId && (
              <p className="text-2xs flex items-center gap-1" style={{ color: 'var(--status-suspicious)' }}>
                <AlertTriangle className="w-3 h-3" /> {t('admin.users.cannotSelfDemote')}
              </p>
            )}
            <div className="flex justify-end gap-2 pt-2">
              <button onClick={() => setEditUser(null)} className="px-3 py-1.5 rounded-lg text-xs" style={{ background: 'var(--bg-card)', border: '1px solid var(--border-default)', color: 'var(--text-secondary)' }}>
                {t('common.cancel')}
              </button>
              <button onClick={handleEditSave} disabled={busy} className="px-3 py-1.5 rounded-lg text-xs font-medium disabled:opacity-50" style={{ background: 'var(--admin-accent-bg)', border: '1px solid var(--admin-accent-border)', color: 'var(--admin-accent-text)' }}>
                {busy ? t('common.saving') : t('common.saveChanges')}
              </button>
            </div>
          </div>
        </Modal>
      )}

      {/* Delete user */}
      {deleteUser && (
        <Modal title={t('admin.users.deleteUser')} onClose={() => setDeleteUser(null)}>
          <div className="space-y-4">
            <div className="flex items-center gap-3 p-3 rounded-lg" style={{ background: 'var(--status-hallucinated-bg)', border: '1px solid var(--status-hallucinated-border)' }}>
              <AlertTriangle className="w-4 h-4 flex-shrink-0" style={{ color: 'var(--status-hallucinated)' }} />
              <p className="text-xs" style={{ color: 'var(--text-secondary)' }}>
                {t('admin.users.deleteConfirmPrefix')} <strong>{deleteUser.name}</strong>? {t('admin.users.deleteCannotUndo')}{' '}
                {transferTo
                  ? t('admin.users.deleteTransferNote', { n: deleteUser.documentCount })
                  : t('admin.users.deleteCascadeNote', { n: deleteUser.documentCount })}
              </p>
            </div>
            {deleteUser.documentCount > 0 && (
              <Field label={t('admin.users.transferLabel')}>
                <select style={{ ...inputStyle, cursor: 'pointer' }} value={transferTo} onChange={(e) => setTransferTo(e.target.value)}>
                  <option value="">{t('admin.users.transferNone')}</option>
                  {transferCandidates.map((u) => (
                    <option key={u.id} value={u.id}>{u.name} ({u.email})</option>
                  ))}
                </select>
              </Field>
            )}
            <div className="flex justify-end gap-2">
              <button onClick={() => setDeleteUser(null)} className="px-3 py-1.5 rounded-lg text-xs" style={{ background: 'var(--bg-card)', border: '1px solid var(--border-default)', color: 'var(--text-secondary)' }}>
                {t('common.cancel')}
              </button>
              <button onClick={handleDelete} disabled={busy} className="px-3 py-1.5 rounded-lg text-xs font-medium disabled:opacity-50" style={{ background: 'var(--status-hallucinated-bg)', border: '1px solid var(--status-hallucinated-border)', color: 'var(--status-hallucinated)' }}>
                {busy ? t('common.deleting') : t('admin.users.deleteUser')}
              </button>
            </div>
          </div>
        </Modal>
      )}

      {/* Reset password */}
      {resetUser && (
        <Modal title={t('admin.users.resetPassword')} onClose={() => { setResetUser(null); setTempPassword(''); }}>
          <div className="space-y-4">
            {!tempPassword ? (
              <>
                <p className="text-xs" style={{ color: 'var(--text-secondary)' }}>
                  {t('admin.users.resetDesc', { name: resetUser.name })}
                </p>
                <div className="flex justify-end gap-2">
                  <button onClick={() => setResetUser(null)} className="px-3 py-1.5 rounded-lg text-xs" style={{ background: 'var(--bg-card)', border: '1px solid var(--border-default)', color: 'var(--text-secondary)' }}>
                    {t('common.cancel')}
                  </button>
                  <button onClick={handleResetPassword} disabled={busy} className="px-3 py-1.5 rounded-lg text-xs font-medium disabled:opacity-50" style={{ background: 'var(--admin-accent-bg)', border: '1px solid var(--admin-accent-border)', color: 'var(--admin-accent-text)' }}>
                    {busy ? t('admin.users.generating') : t('admin.users.generatePw')}
                  </button>
                </div>
              </>
            ) : (
              <>
                <p className="text-xs" style={{ color: 'var(--text-secondary)' }}>
                  {t('admin.users.tempPwReady')}
                </p>
                <div
                  className="px-3 py-2.5 rounded-lg font-mono text-sm font-medium text-center"
                  style={{ background: 'var(--bg-card)', border: '1px solid var(--admin-accent-border)', color: 'var(--admin-accent-text)' }}
                >
                  {tempPassword}
                </div>
                <button
                  onClick={() => { setResetUser(null); setTempPassword(''); }}
                  className="w-full flex items-center justify-center gap-2 px-3 py-1.5 rounded-lg text-xs font-medium"
                  style={{ background: 'var(--status-verified-bg)', border: '1px solid var(--status-verified-border)', color: 'var(--status-verified)' }}
                >
                  <Check className="w-3.5 h-3.5" /> {t('common.done')}
                </button>
              </>
            )}
          </div>
        </Modal>
      )}

      {/* Toast */}
      {toast && (
        <div
          className="fixed bottom-5 right-5 px-4 py-2.5 rounded-lg text-xs font-medium z-50 animate-in"
          style={{
            background: 'var(--bg-elevated)',
            border: '1px solid var(--admin-accent-border)',
            color: 'var(--text-primary)',
            boxShadow: '0 4px 20px rgba(0,0,0,0.3)',
          }}
        >
          {toast}
        </div>
      )}
    </div>
  );
};
