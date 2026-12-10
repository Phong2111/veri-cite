import React, { useEffect, useState, useCallback } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import {
  ArrowLeft,
  Mail,
  Building,
  Calendar,
  Clock,
  Lock,
  Unlock,
  KeyRound,
  Pencil,
  Trash2,
  FileText,
  Activity,
  CheckCircle,
  AlertTriangle,
  XCircle,
  ExternalLink,
  Shield,
  X,
  Check,
} from 'lucide-react';
import { adminApi } from '../../services/adminApi';
import type {
  AdminUser,
  AdminUserDetail as IAdminUserDetail,
  UserRole,
  UserStatus,
} from '../../types/admin';
import { RefreshControl } from '../../components/ui/RefreshControl';
import { subscribeAdminEvents } from '../../services/adminEvents';

// ─── Badges & Helpers ──────────────────────────────────────────────────────────
const RoleBadge: React.FC<{ role: UserRole }> = ({ role }) => {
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
      className="text-xs font-medium px-2 py-0.5 rounded-full capitalize"
      style={{ background: s.bg, color: s.color, border: `1px solid ${s.border}` }}
    >
      {role}
    </span>
  );
};

const StatusBadge: React.FC<{ status: UserStatus }> = ({ status }) => (
  <span
    className="text-xs font-medium px-2 py-0.5 rounded-full capitalize"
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
    {status}
  </span>
);

const getIntegrityColor = (score: number) => {
  if (score === 0) return 'var(--text-muted)';
  if (score >= 80) return 'var(--status-verified)';
  if (score >= 65) return 'var(--status-suspicious)';
  return 'var(--status-hallucinated)';
};

export const AdminUserDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();

  const [user, setUser] = useState<IAdminUserDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<'documents' | 'activity'>('documents');

  // Modals & action states
  const [showEditModal, setShowEditModal] = useState(false);
  const [editName, setEditName] = useState('');
  const [editDept, setEditDept] = useState('');
  const [editRole, setEditRole] = useState<UserRole>('student');
  const [submitting, setSubmitting] = useState(false);

  const [tempPassword, setTempPassword] = useState<string | null>(null);
  const [showDeleteConfirm, setShowDeleteConfirm] = useState(false);
  const [transferTo, setTransferTo] = useState('');
  const [transferCandidates, setTransferCandidates] = useState<AdminUser[]>([]);
  const [actionSuccess, setActionSuccess] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);
  const [refreshing, setRefreshing] = useState(false);
  const [lastUpdated, setLastUpdated] = useState<Date | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [currentAdminId, setCurrentAdminId] = useState('');

  const isSelf = !!currentAdminId && user?.id === currentAdminId;
  const modalOpen = showEditModal || showDeleteConfirm || !!tempPassword;

  const loadUser = useCallback(
    async (silent = false) => {
      if (!id) return;
      if (silent) setRefreshing(true);
      else setLoading(true);
      try {
        const data = await adminApi.getUserById(id);
        setUser(data);
        setLoadError(null);
        setLastUpdated(new Date());
        if (!silent) {
          setEditName(data.name);
          setEditDept(data.department);
          setEditRole(data.role);
        }
      } catch (err) {
        setLoadError(err instanceof Error ? err.message : 'Failed to load user');
        if (!silent) setUser(null);
      } finally {
        setLoading(false);
        setRefreshing(false);
      }
    },
    [id]
  );

  useEffect(() => {
    loadUser();
  }, [loadUser]);

  useEffect(() => {
    adminApi.getMe().then((me) => setCurrentAdminId(me.id)).catch(() => {});
  }, []);

  // Real-time sync: poll every 15s while idle and the tab is visible
  useEffect(() => {
    if (modalOpen) return;
    const t = setInterval(() => {
      if (document.visibilityState === 'visible') loadUser(true);
    }, 15000);
    return () => clearInterval(t);
  }, [loadUser, modalOpen]);

  // Real-time push (SSE): refetch (debounced) when users/documents/audit change
  useEffect(() => {
    if (modalOpen) return;
    let debounce: ReturnType<typeof setTimeout> | undefined;
    const unsub = subscribeAdminEvents((topics) => {
      if (!topics.some((t) => ['users', 'documents', 'audit'].includes(t))) return;
      if (debounce) clearTimeout(debounce);
      debounce = setTimeout(() => {
        if (document.visibilityState === 'visible') loadUser(true);
      }, 300);
    });
    return () => {
      if (debounce) clearTimeout(debounce);
      unsub();
    };
  }, [loadUser, modalOpen]);

  // Load other users as document-transfer targets when the delete modal opens
  useEffect(() => {
    if (!showDeleteConfirm || !id) return;
    setTransferTo('');
    adminApi
      .getUsers({ pageSize: 100 })
      .then((r) => setTransferCandidates(r.items.filter((u) => u.id !== id && u.status === 'active')))
      .catch(() => setTransferCandidates([]));
  }, [showDeleteConfirm, id]);

  const triggerToast = (msg: string) => {
    setActionError(null);
    setActionSuccess(msg);
    setTimeout(() => setActionSuccess(null), 3500);
  };

  const fail = (err: unknown, fallback: string) => {
    setActionError(err instanceof Error && err.message ? err.message : fallback);
    setTimeout(() => setActionError(null), 6000);
  };

  const handleToggleStatus = async () => {
    if (!user) return;
    const newStatus: UserStatus = user.status === 'active' ? 'locked' : 'active';
    try {
      await adminApi.updateUser(user.id, { status: newStatus });
      setUser({ ...user, status: newStatus });
      triggerToast(`User account has been ${newStatus === 'locked' ? 'locked' : 'activated'}.`);
    } catch (err) {
      fail(err, 'Failed to update status');
    }
  };

  const handleResetPassword = async () => {
    if (!user) return;
    try {
      const res = await adminApi.resetUserPassword(user.id);
      setTempPassword(res.tempPassword);
    } catch (err) {
      fail(err, 'Failed to reset password');
    }
  };

  const handleSaveEdit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!user) return;
    setSubmitting(true);
    try {
      const updated = await adminApi.updateUser(user.id, {
        name: editName,
        department: editDept,
        role: editRole,
      });
      setUser({ ...user, ...updated });
      setShowEditModal(false);
      triggerToast('User profile updated successfully.');
    } catch (err) {
      fail(err, 'Failed to update user profile');
    } finally {
      setSubmitting(false);
    }
  };

  const handleDeleteUser = async () => {
    if (!user) return;
    setSubmitting(true);
    try {
      await adminApi.deleteUser(user.id, transferTo || undefined);
      navigate('/admin/users');
    } catch (err) {
      setShowDeleteConfirm(false);
      fail(err, 'Failed to delete user');
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[50vh] gap-3">
        <div
          className="w-8 h-8 rounded-full border-2 border-t-transparent animate-spin"
          style={{ borderColor: 'var(--admin-accent-border)', borderTopColor: 'var(--admin-accent)' }}
        />
        <p className="text-xs" style={{ color: 'var(--text-muted)' }}>
          Loading user details…
        </p>
      </div>
    );
  }

  if (!user) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[50vh] gap-4">
        <AlertTriangle className="w-10 h-10" style={{ color: 'var(--status-suspicious)' }} />
        <h2 className="text-lg font-semibold" style={{ color: 'var(--text-primary)' }}>
          User Not Found
        </h2>
        <p className="text-xs" style={{ color: 'var(--text-muted)' }}>
          The requested user could not be found or has been removed.
        </p>
        <Link
          to="/admin/users"
          className="text-xs px-3 py-1.5 rounded-lg flex items-center gap-1.5 font-medium transition-all"
          style={{
            background: 'var(--bg-elevated)',
            border: '1px solid var(--border-default)',
            color: 'var(--text-primary)',
          }}
        >
          <ArrowLeft className="w-3.5 h-3.5" /> Back to Users
        </Link>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Toast Alert */}
      {actionSuccess && (
        <div
          className="flex items-center gap-2 px-4 py-2.5 rounded-xl text-xs font-medium border shadow-sm animate-in fade-in"
          style={{
            background: 'var(--status-verified-bg)',
            borderColor: 'var(--status-verified-border)',
            color: 'var(--status-verified)',
          }}
        >
          <Check className="w-4 h-4 shrink-0" />
          <span>{actionSuccess}</span>
        </div>
      )}

      {actionError && (
        <div
          className="px-4 py-2.5 rounded-xl text-xs border"
          style={{
            background: 'var(--status-hallucinated-bg)',
            borderColor: 'var(--status-hallucinated-border)',
            color: 'var(--status-hallucinated)',
          }}
        >
          {actionError}
        </div>
      )}

      {/* Top Breadcrumb & Actions Bar */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <Link
            to="/admin/users"
            className="w-8 h-8 rounded-lg flex items-center justify-center transition-all hover:opacity-80"
            style={{
              background: 'var(--bg-card)',
              border: '1px solid var(--border-default)',
              color: 'var(--text-secondary)',
            }}
            title="Back to User List"
          >
            <ArrowLeft className="w-4 h-4" />
          </Link>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-lg font-semibold" style={{ color: 'var(--text-primary)' }}>
                {user.name}
              </h1>
              <RoleBadge role={user.role} />
              <StatusBadge status={user.status} />
            </div>
            <p className="text-xs" style={{ color: 'var(--text-muted)' }}>
              User ID: <span className="font-mono">{user.id}</span>
            </p>
          </div>
        </div>

        {/* Action Buttons */}
        <div className="flex items-center gap-2 flex-wrap">
          <RefreshControl
            refreshing={refreshing}
            lastUpdated={lastUpdated}
            onRefresh={() => loadUser(true)}
            error={loadError}
            intervalSec={15}
          />
          <button
            onClick={() => setShowEditModal(true)}
            className="px-3 py-1.5 rounded-lg text-xs font-medium flex items-center gap-1.5 transition-all hover:opacity-90"
            style={{
              background: 'var(--bg-card)',
              border: '1px solid var(--border-default)',
              color: 'var(--text-primary)',
            }}
          >
            <Pencil className="w-3.5 h-3.5" /> Edit Profile
          </button>
          <button
            onClick={handleToggleStatus}
            disabled={isSelf}
            title={isSelf ? 'Cannot lock your own administrator account' : undefined}
            className="px-3 py-1.5 rounded-lg text-xs font-medium flex items-center gap-1.5 transition-all hover:opacity-90 disabled:opacity-40 disabled:cursor-not-allowed"
            style={
              user.status === 'active'
                ? {
                    background: 'rgba(239,68,68,0.08)',
                    border: '1px solid rgba(239,68,68,0.22)',
                    color: '#f87171',
                  }
                : {
                    background: 'var(--status-verified-bg)',
                    border: '1px solid var(--status-verified-border)',
                    color: 'var(--status-verified)',
                  }
            }
          >
            {user.status === 'active' ? (
              <>
                <Lock className="w-3.5 h-3.5" /> Lock Account
              </>
            ) : (
              <>
                <Unlock className="w-3.5 h-3.5" /> Unlock Account
              </>
            )}
          </button>
          <button
            onClick={handleResetPassword}
            className="px-3 py-1.5 rounded-lg text-xs font-medium flex items-center gap-1.5 transition-all hover:opacity-90"
            style={{
              background: 'var(--bg-card)',
              border: '1px solid var(--border-default)',
              color: 'var(--text-primary)',
            }}
          >
            <KeyRound className="w-3.5 h-3.5" /> Reset Password
          </button>
          <button
            onClick={() => setShowDeleteConfirm(true)}
            disabled={isSelf}
            title={isSelf ? 'Cannot delete your own administrator account' : undefined}
            className="px-3 py-1.5 rounded-lg text-xs font-medium flex items-center gap-1.5 transition-all hover:opacity-90 disabled:opacity-40 disabled:cursor-not-allowed"
            style={{
              background: 'rgba(239,68,68,0.08)',
              border: '1px solid rgba(239,68,68,0.22)',
              color: '#f87171',
            }}
          >
            <Trash2 className="w-3.5 h-3.5" /> Delete
          </button>
        </div>
      </div>

      {/* Main Grid: Left Profile Card (1/3) + Right Tabs (2/3) */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Column: Profile Card */}
        <div className="space-y-6">
          <div
            className="rounded-xl p-5 space-y-5"
            style={{
              background: 'var(--bg-card)',
              border: '1px solid var(--border-default)',
            }}
          >
            {/* Avatar & Main Info */}
            <div className="flex items-center gap-4">
              <div
                className="w-16 h-16 rounded-full flex items-center justify-center text-xl font-bold font-mono shrink-0 shadow-sm"
                style={{
                  background: 'var(--admin-accent-bg)',
                  border: '2px solid var(--admin-accent-border)',
                  color: 'var(--admin-accent-text)',
                }}
              >
                {user.avatar ? (
                  <img src={user.avatar} alt={user.name} className="w-full h-full rounded-full object-cover" />
                ) : (
                  user.name.charAt(0).toUpperCase()
                )}
              </div>
              <div className="min-w-0">
                <h3 className="text-base font-semibold truncate" style={{ color: 'var(--text-primary)' }}>
                  {user.name}
                </h3>
                <div className="flex items-center gap-1.5 text-xs mt-0.5" style={{ color: 'var(--text-muted)' }}>
                  <Mail className="w-3.5 h-3.5 shrink-0" />
                  <span className="truncate">{user.email}</span>
                </div>
                <div className="flex items-center gap-1.5 text-xs mt-1" style={{ color: 'var(--text-secondary)' }}>
                  <Building className="w-3.5 h-3.5 shrink-0" />
                  <span>{user.department || 'General'}</span>
                </div>
              </div>
            </div>

            <div className="pt-4 border-t space-y-2.5 text-xs" style={{ borderColor: 'var(--border-subtle)' }}>
              <div className="flex items-center justify-between">
                <span className="flex items-center gap-1.5" style={{ color: 'var(--text-muted)' }}>
                  <Calendar className="w-3.5 h-3.5" /> Registered
                </span>
                <span className="font-mono" style={{ color: 'var(--text-secondary)' }}>
                  {new Date(user.createdAt).toLocaleDateString()}
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="flex items-center gap-1.5" style={{ color: 'var(--text-muted)' }}>
                  <Clock className="w-3.5 h-3.5" /> Last Active
                </span>
                <span className="font-mono" style={{ color: 'var(--text-secondary)' }}>
                  {user.lastLogin ? new Date(user.lastLogin).toLocaleString() : 'Never'}
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="flex items-center gap-1.5" style={{ color: 'var(--text-muted)' }}>
                  <Shield className="w-3.5 h-3.5" /> System Role
                </span>
                <RoleBadge role={user.role} />
              </div>
            </div>
          </div>

          {/* User Research & Verification Stats */}
          <div
            className="rounded-xl p-5 space-y-4"
            style={{
              background: 'var(--bg-card)',
              border: '1px solid var(--border-default)',
            }}
          >
            <h4 className="text-xs font-semibold uppercase tracking-wider" style={{ color: 'var(--text-muted)' }}>
              Integrity Summary
            </h4>

            <div className="grid grid-cols-2 gap-3">
              <div
                className="p-3 rounded-lg"
                style={{ background: 'var(--bg-elevated)', border: '1px solid var(--border-subtle)' }}
              >
                <p className="text-2xs" style={{ color: 'var(--text-muted)' }}>
                  Total Documents
                </p>
                <p className="text-xl font-bold mt-1" style={{ color: 'var(--text-primary)' }}>
                  {user.stats.totalDocuments}
                </p>
              </div>
              <div
                className="p-3 rounded-lg"
                style={{ background: 'var(--bg-elevated)', border: '1px solid var(--border-subtle)' }}
              >
                <p className="text-2xs" style={{ color: 'var(--text-muted)' }}>
                  Avg Integrity Score
                </p>
                <p
                  className="text-xl font-bold mt-1"
                  style={{ color: getIntegrityColor(user.stats.avgIntegrityScore) }}
                >
                  {user.stats.avgIntegrityScore}%
                </p>
              </div>
            </div>

            {/* Citations breakdown mini list */}
            <div className="space-y-2 pt-2">
              <div className="flex items-center justify-between text-xs">
                <span className="flex items-center gap-1.5" style={{ color: 'var(--status-verified)' }}>
                  <CheckCircle className="w-3.5 h-3.5" /> Verified Citations
                </span>
                <span className="font-semibold font-mono" style={{ color: 'var(--text-primary)' }}>
                  {user.stats.verified}
                </span>
              </div>
              <div className="flex items-center justify-between text-xs">
                <span className="flex items-center gap-1.5" style={{ color: 'var(--status-suspicious)' }}>
                  <AlertTriangle className="w-3.5 h-3.5" /> Suspicious Citations
                </span>
                <span className="font-semibold font-mono" style={{ color: 'var(--text-primary)' }}>
                  {user.stats.suspicious}
                </span>
              </div>
              <div className="flex items-center justify-between text-xs">
                <span className="flex items-center gap-1.5" style={{ color: 'var(--status-hallucinated)' }}>
                  <XCircle className="w-3.5 h-3.5" /> Hallucinated Citations
                </span>
                <span className="font-semibold font-mono" style={{ color: 'var(--text-primary)' }}>
                  {user.stats.hallucinated}
                </span>
              </div>
            </div>
          </div>
        </div>

        {/* Right Column: Tabbed Content (Documents & Activity) */}
        <div className="lg:col-span-2 space-y-4">
          {/* Tab Headers */}
          <div
            className="flex items-center gap-2 p-1 rounded-xl w-fit"
            style={{
              background: 'var(--bg-card)',
              border: '1px solid var(--border-default)',
            }}
          >
            <button
              onClick={() => setActiveTab('documents')}
              className="flex items-center gap-2 px-3 py-1.5 rounded-lg text-xs font-medium transition-all"
              style={{
                background: activeTab === 'documents' ? 'var(--bg-elevated)' : 'transparent',
                color: activeTab === 'documents' ? 'var(--text-primary)' : 'var(--text-secondary)',
                boxShadow: activeTab === 'documents' ? '0 1px 2px rgba(0,0,0,0.1)' : 'none',
              }}
            >
              <FileText className="w-3.5 h-3.5" /> Documents ({user.documents.length})
            </button>
            <button
              onClick={() => setActiveTab('activity')}
              className="flex items-center gap-2 px-3 py-1.5 rounded-lg text-xs font-medium transition-all"
              style={{
                background: activeTab === 'activity' ? 'var(--bg-elevated)' : 'transparent',
                color: activeTab === 'activity' ? 'var(--text-primary)' : 'var(--text-secondary)',
                boxShadow: activeTab === 'activity' ? '0 1px 2px rgba(0,0,0,0.1)' : 'none',
              }}
            >
              <Activity className="w-3.5 h-3.5" /> Activity Logs ({user.auditLogs.length})
            </button>
          </div>

          {/* Tab 1: Documents */}
          {activeTab === 'documents' && (
            <div
              className="rounded-xl overflow-hidden border"
              style={{
                background: 'var(--bg-card)',
                borderColor: 'var(--border-default)',
              }}
            >
              {user.documents.length === 0 ? (
                <div className="p-8 text-center text-xs" style={{ color: 'var(--text-muted)' }}>
                  No documents uploaded by this user yet.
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
                        <th className="py-2.5 px-4">Filename</th>
                        <th className="py-2.5 px-3">Date</th>
                        <th className="py-2.5 px-3">Citations</th>
                        <th className="py-2.5 px-3">Integrity</th>
                        <th className="py-2.5 px-3 text-right">Action</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y" style={{ borderColor: 'var(--border-subtle)' }}>
                      {user.documents.map((doc) => (
                        <tr
                          key={doc.id}
                          className="hover:bg-white/[0.02] transition-colors"
                          style={{ color: 'var(--text-secondary)' }}
                        >
                          <td className="py-3 px-4 font-medium text-white flex items-center gap-2">
                            <FileText className="w-4 h-4 shrink-0 text-zinc-400" />
                            <span className="truncate max-w-xs">{doc.filename}</span>
                          </td>
                          <td className="py-3 px-3 font-mono text-zinc-400">
                            {new Date(doc.uploadDate).toLocaleDateString()}
                          </td>
                          <td className="py-3 px-3">
                            <div className="flex items-center gap-2 font-mono">
                              <span style={{ color: 'var(--status-verified)' }}>{doc.verified}</span>
                              <span style={{ color: 'var(--text-muted)' }}>/</span>
                              <span style={{ color: 'var(--status-suspicious)' }}>{doc.suspicious}</span>
                              <span style={{ color: 'var(--text-muted)' }}>/</span>
                              <span style={{ color: 'var(--status-hallucinated)' }}>{doc.hallucinated}</span>
                            </div>
                          </td>
                          <td className="py-3 px-3">
                            <span
                              className="font-semibold font-mono px-2 py-0.5 rounded text-2xs"
                              style={{
                                color: getIntegrityColor(doc.integrityScore),
                                background: 'rgba(255,255,255,0.03)',
                                border: `1px solid ${getIntegrityColor(doc.integrityScore)}30`,
                              }}
                            >
                              {doc.integrityScore}%
                            </span>
                          </td>
                          <td className="py-3 px-3 text-right">
                            <Link
                              to={`/reports/${doc.id}`}
                              className="inline-flex items-center gap-1 text-xs hover:underline"
                              style={{ color: 'var(--admin-accent-text)' }}
                            >
                              View Report <ExternalLink className="w-3 h-3" />
                            </Link>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          )}

          {/* Tab 2: Activity Logs */}
          {activeTab === 'activity' && (
            <div
              className="rounded-xl overflow-hidden border"
              style={{
                background: 'var(--bg-card)',
                borderColor: 'var(--border-default)',
              }}
            >
              {user.auditLogs.length === 0 ? (
                <div className="p-8 text-center text-xs" style={{ color: 'var(--text-muted)' }}>
                  No activity logs recorded for this user.
                </div>
              ) : (
                <div className="divide-y" style={{ borderColor: 'var(--border-subtle)' }}>
                  {user.auditLogs.map((log) => (
                    <div key={log.id} className="p-4 flex items-start justify-between gap-3 text-xs">
                      <div className="space-y-1">
                        <div className="flex items-center gap-2">
                          <span
                            className="font-mono text-2xs font-semibold px-1.5 py-0.5 rounded"
                            style={{
                              background: 'var(--bg-elevated)',
                              border: '1px solid var(--border-default)',
                              color: 'var(--text-primary)',
                            }}
                          >
                            {log.action}
                          </span>
                          {log.targetLabel && (
                            <span style={{ color: 'var(--text-secondary)' }}>{log.targetLabel}</span>
                          )}
                        </div>
                        {log.detail && <p style={{ color: 'var(--text-muted)' }}>{log.detail}</p>}
                        {log.ip && (
                          <p className="font-mono text-2xs" style={{ color: 'var(--text-xmuted)' }}>
                            IP: {log.ip}
                          </p>
                        )}
                      </div>
                      <span className="font-mono text-2xs shrink-0" style={{ color: 'var(--text-muted)' }}>
                        {new Date(log.createdAt).toLocaleString()}
                      </span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>
      </div>

      {/* Edit Profile Modal */}
      {showEditModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm animate-in fade-in">
          <div
            className="w-full max-w-md rounded-xl p-5 border space-y-4 shadow-xl"
            style={{
              background: 'var(--bg-card)',
              borderColor: 'var(--border-strong)',
            }}
          >
            <div className="flex items-center justify-between pb-3 border-b" style={{ borderColor: 'var(--border-subtle)' }}>
              <h3 className="text-sm font-semibold" style={{ color: 'var(--text-primary)' }}>
                Edit User Profile
              </h3>
              <button
                onClick={() => setShowEditModal(false)}
                className="p-1 rounded-lg hover:opacity-75"
                style={{ color: 'var(--text-muted)' }}
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <form onSubmit={handleSaveEdit} className="space-y-4">
              <div className="space-y-1">
                <label className="text-xs font-medium" style={{ color: 'var(--text-secondary)' }}>
                  Full Name
                </label>
                <input
                  type="text"
                  required
                  value={editName}
                  onChange={(e) => setEditName(e.target.value)}
                  className="w-full px-3 py-2 rounded-lg text-xs outline-none"
                  style={{
                    background: 'var(--bg-elevated)',
                    border: '1px solid var(--border-default)',
                    color: 'var(--text-primary)',
                  }}
                />
              </div>

              <div className="space-y-1">
                <label className="text-xs font-medium" style={{ color: 'var(--text-secondary)' }}>
                  Department
                </label>
                <input
                  type="text"
                  value={editDept}
                  onChange={(e) => setEditDept(e.target.value)}
                  className="w-full px-3 py-2 rounded-lg text-xs outline-none"
                  style={{
                    background: 'var(--bg-elevated)',
                    border: '1px solid var(--border-default)',
                    color: 'var(--text-primary)',
                  }}
                />
              </div>

              <div className="space-y-1">
                <label className="text-xs font-medium" style={{ color: 'var(--text-secondary)' }}>
                  Role
                </label>
                <select
                  value={editRole}
                  disabled={isSelf}
                  onChange={(e) => setEditRole(e.target.value as UserRole)}
                  className="w-full px-3 py-2 rounded-lg text-xs outline-none disabled:opacity-50"
                  style={{
                    background: 'var(--bg-elevated)',
                    border: '1px solid var(--border-default)',
                    color: 'var(--text-primary)',
                  }}
                >
                  <option value="student">Student</option>
                  <option value="lecturer">Lecturer</option>
                  <option value="admin">Administrator</option>
                </select>
                {isSelf && (
                  <p className="text-2xs flex items-center gap-1 pt-0.5" style={{ color: 'var(--status-suspicious)' }}>
                    <AlertTriangle className="w-3 h-3" /> Cannot demote your own admin role
                  </p>
                )}
              </div>

              <div className="flex items-center justify-end gap-2 pt-3 border-t" style={{ borderColor: 'var(--border-subtle)' }}>
                <button
                  type="button"
                  onClick={() => setShowEditModal(false)}
                  className="px-3 py-1.5 rounded-lg text-xs font-medium"
                  style={{
                    background: 'var(--bg-elevated)',
                    color: 'var(--text-secondary)',
                  }}
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={submitting}
                  className="px-4 py-1.5 rounded-lg text-xs font-semibold flex items-center gap-1.5"
                  style={{
                    background: 'var(--admin-accent)',
                    color: '#000',
                  }}
                >
                  {submitting ? 'Saving…' : 'Save Changes'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Temp Password Dialog */}
      {tempPassword && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm animate-in fade-in">
          <div
            className="w-full max-w-sm rounded-xl p-5 border space-y-4 shadow-xl"
            style={{
              background: 'var(--bg-card)',
              borderColor: 'var(--border-strong)',
            }}
          >
            <div className="flex items-center gap-2 text-amber-400">
              <KeyRound className="w-5 h-5" />
              <h3 className="text-sm font-semibold" style={{ color: 'var(--text-primary)' }}>
                Temporary Password Generated
              </h3>
            </div>
            <p className="text-xs" style={{ color: 'var(--text-secondary)' }}>
              Please share this temporary password with <strong>{user.name}</strong>. It will be required at their next login.
            </p>
            <div
              className="p-3 rounded-lg font-mono text-center text-sm font-bold select-all tracking-wider"
              style={{
                background: 'var(--bg-elevated)',
                border: '1px solid var(--admin-accent-border)',
                color: 'var(--admin-accent-text)',
              }}
            >
              {tempPassword}
            </div>
            <button
              onClick={() => setTempPassword(null)}
              className="w-full py-2 rounded-lg text-xs font-semibold"
              style={{ background: 'var(--admin-accent)', color: '#000' }}
            >
              Done
            </button>
          </div>
        </div>
      )}

      {/* Delete User Confirm Dialog */}
      {showDeleteConfirm && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm animate-in fade-in">
          <div
            className="w-full max-w-sm rounded-xl p-5 border space-y-4 shadow-xl"
            style={{
              background: 'var(--bg-card)',
              borderColor: 'rgba(239,68,68,0.3)',
            }}
          >
            <div className="flex items-center gap-2 text-red-400">
              <AlertTriangle className="w-5 h-5" />
              <h3 className="text-sm font-semibold" style={{ color: 'var(--text-primary)' }}>
                Delete User Account?
              </h3>
            </div>
            <p className="text-xs" style={{ color: 'var(--text-secondary)' }}>
              Are you sure you want to permanently delete <strong>{user.name}</strong>? This action cannot be undone.
            </p>
            <div className="space-y-1.5 text-xs">
              <label className="font-medium" style={{ color: 'var(--text-secondary)' }}>
                Transfer {user.documentCount} document(s) to
              </label>
              <select
                id="delete-transfer-to"
                value={transferTo}
                onChange={(e) => setTransferTo(e.target.value)}
                className="w-full px-3 py-2 rounded-lg outline-none text-xs"
                style={{
                  background: 'var(--bg-elevated)',
                  border: '1px solid var(--border-default)',
                  color: 'var(--text-primary)',
                }}
              >
                <option value="">— Do not transfer (delete documents too) —</option>
                {transferCandidates.map((u) => (
                  <option key={u.id} value={u.id}>
                    {u.name} ({u.email})
                  </option>
                ))}
              </select>
              {!transferTo && user.documentCount > 0 && (
                <span className="text-3xs block" style={{ color: 'var(--status-hallucinated)' }}>
                  Warning: all documents and reports of this user will be permanently deleted.
                </span>
              )}
            </div>
            <div className="flex items-center justify-end gap-2 pt-2">
              <button
                type="button"
                onClick={() => setShowDeleteConfirm(false)}
                className="px-3 py-1.5 rounded-lg text-xs font-medium"
                style={{ background: 'var(--bg-elevated)', color: 'var(--text-secondary)' }}
              >
                Cancel
              </button>
              <button
                type="button"
                onClick={handleDeleteUser}
                disabled={submitting}
                className="px-3 py-1.5 rounded-lg text-xs font-semibold text-white bg-red-600 hover:bg-red-500"
              >
                {submitting ? 'Deleting…' : 'Confirm Delete'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default AdminUserDetail;
