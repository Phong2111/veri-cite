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
import { useLanguage } from '../../contexts/LanguageContext';
import { roleLabel } from '../../i18n';

// ─── Badges & Helpers ──────────────────────────────────────────────────────────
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
      className="text-xs font-medium px-2 py-0.5 rounded-full"
      style={{ background: s.bg, color: s.color, border: `1px solid ${s.border}` }}
    >
      {roleLabel(lang, role)}
    </span>
  );
};

const StatusBadge: React.FC<{ status: UserStatus }> = ({ status }) => {
  const { t } = useLanguage();
  return (
    <span
      className="text-xs font-medium px-2 py-0.5 rounded-full"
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

const getIntegrityColor = (score: number) => {
  if (score === 0) return 'var(--text-muted)';
  if (score >= 80) return 'var(--status-verified)';
  if (score >= 65) return 'var(--status-suspicious)';
  return 'var(--status-hallucinated)';
};

export const AdminUserDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { lang, t } = useLanguage();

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
      triggerToast(
        newStatus === 'locked'
          ? t('admin.users.lockedToast', { name: user.name })
          : t('admin.users.unlockedToast', { name: user.name }),
      );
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
      triggerToast(t('admin.users.updatedToast'));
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
          {t('admin.userDetail.loading')}
        </p>
      </div>
    );
  }

  if (!user) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[50vh] gap-4">
        <AlertTriangle className="w-10 h-10" style={{ color: 'var(--status-suspicious)' }} />
        <h2 className="text-lg font-semibold" style={{ color: 'var(--text-primary)' }}>
          {t('admin.userDetail.notFound')}
        </h2>
        <p className="text-xs" style={{ color: 'var(--text-muted)' }}>
          {t('admin.userDetail.notFoundDesc')}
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
          <ArrowLeft className="w-3.5 h-3.5" /> {t('admin.userDetail.backToList')}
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
            <Pencil className="w-3.5 h-3.5" /> {t('admin.userDetail.editProfile')}
          </button>
          <button
            onClick={handleToggleStatus}
            disabled={isSelf}
            title={isSelf ? t('admin.users.cannotSelfLock') : undefined}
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
                <Lock className="w-3.5 h-3.5" /> {t('admin.users.lockAccount')}
              </>
            ) : (
              <>
                <Unlock className="w-3.5 h-3.5" /> {t('admin.users.unlockAccount')}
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
            <KeyRound className="w-3.5 h-3.5" /> {t('admin.users.resetPassword')}
          </button>
          <button
            onClick={() => setShowDeleteConfirm(true)}
            disabled={isSelf}
            title={isSelf ? t('admin.users.cannotSelfDelete') : undefined}
            className="px-3 py-1.5 rounded-lg text-xs font-medium flex items-center gap-1.5 transition-all hover:opacity-90 disabled:opacity-40 disabled:cursor-not-allowed"
            style={{
              background: 'rgba(239,68,68,0.08)',
              border: '1px solid rgba(239,68,68,0.22)',
              color: '#f87171',
            }}
          >
            <Trash2 className="w-3.5 h-3.5" /> {t('common.delete')}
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
                  <Calendar className="w-3.5 h-3.5" /> {t('admin.userDetail.registered')}
                </span>
                <span className="font-mono" style={{ color: 'var(--text-secondary)' }}>
                  {new Date(user.createdAt).toLocaleDateString(lang === 'vi' ? 'vi-VN' : 'en-US')}
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="flex items-center gap-1.5" style={{ color: 'var(--text-muted)' }}>
                  <Clock className="w-3.5 h-3.5" /> {t('admin.userDetail.lastActive')}
                </span>
                <span className="font-mono" style={{ color: 'var(--text-secondary)' }}>
                  {user.lastLogin ? new Date(user.lastLogin).toLocaleString(lang === 'vi' ? 'vi-VN' : 'en-US') : t('common.never')}
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="flex items-center gap-1.5" style={{ color: 'var(--text-muted)' }}>
                  <Shield className="w-3.5 h-3.5" /> {t('admin.userDetail.systemRole')}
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
              {t('admin.userDetail.integritySummary')}
            </h4>

            <div className="grid grid-cols-2 gap-3">
              <div
                className="p-3 rounded-lg"
                style={{ background: 'var(--bg-elevated)', border: '1px solid var(--border-subtle)' }}
              >
                <p className="text-2xs" style={{ color: 'var(--text-muted)' }}>
                  {t('admin.userDetail.totalDocs')}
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
                  {t('admin.userDetail.avgScore')}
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
                  <CheckCircle className="w-3.5 h-3.5" /> {t('admin.userDetail.verifiedCits')}
                </span>
                <span className="font-semibold font-mono" style={{ color: 'var(--text-primary)' }}>
                  {user.stats.verified}
                </span>
              </div>
              <div className="flex items-center justify-between text-xs">
                <span className="flex items-center gap-1.5" style={{ color: 'var(--status-suspicious)' }}>
                  <AlertTriangle className="w-3.5 h-3.5" /> {t('admin.userDetail.suspiciousCits')}
                </span>
                <span className="font-semibold font-mono" style={{ color: 'var(--text-primary)' }}>
                  {user.stats.suspicious}
                </span>
              </div>
              <div className="flex items-center justify-between text-xs">
                <span className="flex items-center gap-1.5" style={{ color: 'var(--status-hallucinated)' }}>
                  <XCircle className="w-3.5 h-3.5" /> {t('admin.userDetail.hallucinatedCits')}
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
              <FileText className="w-3.5 h-3.5" /> {t('admin.userDetail.tabDocs', { n: user.documents.length })}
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
              <Activity className="w-3.5 h-3.5" /> {t('admin.userDetail.tabActivity', { n: user.auditLogs.length })}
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
                  {t('admin.userDetail.noDocs')}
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
                        <th className="py-2.5 px-4">{t('admin.docs.col.filename')}</th>
                        <th className="py-2.5 px-3">{t('common.date')}</th>
                        <th className="py-2.5 px-3">{t('admin.docs.col.citations')}</th>
                        <th className="py-2.5 px-3">{t('admin.docs.col.integrity')}</th>
                        <th className="py-2.5 px-3 text-right">{t('common.action')}</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y" style={{ borderColor: 'var(--border-subtle)' }}>
                      {user.documents.map((doc) => (
                        <tr
                          key={doc.id}
                          className="hover-row transition-colors"
                          style={{ color: 'var(--text-secondary)' }}
                        >
                          <td className="py-3 px-4 font-semibold flex items-center gap-2" style={{ color: 'var(--text-primary)' }}>
                            <FileText className="w-4 h-4 shrink-0" style={{ color: 'var(--text-muted)' }} />
                            <span className="truncate max-w-xs">{doc.filename}</span>
                          </td>
                          <td className="py-3 px-3 font-mono" style={{ color: 'var(--text-secondary)' }}>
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
                              {t('common.viewReport')} <ExternalLink className="w-3 h-3" />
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
                  {t('admin.userDetail.noActivity')}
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
                {t('admin.userDetail.editProfile')}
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
                  {t('settings.profile.fullName')}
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
                  {t('settings.profile.department')}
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
                  {t('admin.users.col.role')}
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
                  <option value="student">{t('role.student')}</option>
                  <option value="lecturer">{t('role.lecturer')}</option>
                  <option value="admin">{t('role.admin')}</option>
                </select>
                {isSelf && (
                  <p className="text-2xs flex items-center gap-1 pt-0.5" style={{ color: 'var(--status-suspicious)' }}>
                    <AlertTriangle className="w-3 h-3" /> {t('admin.users.cannotSelfDemote')}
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
                  {t('common.cancel')}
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
                  {submitting ? t('common.saving') : t('common.saveChanges')}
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
                {t('admin.users.resetPassword')}
              </h3>
            </div>
            <p className="text-xs" style={{ color: 'var(--text-secondary)' }}>
              {t('admin.users.tempPwReady')}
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
              {t('common.done')}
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
                {t('admin.userDetail.deleteTitle')}
              </h3>
            </div>
            <p className="text-xs" style={{ color: 'var(--text-secondary)' }}>
              {t('admin.users.deleteConfirmPrefix')} <strong>{user.name}</strong>? {t('admin.users.deleteCannotUndo')}
            </p>
            <div className="space-y-1.5 text-xs">
              <label className="font-medium" style={{ color: 'var(--text-secondary)' }}>
                {t('admin.users.transferLabel')}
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
                <option value="">{t('admin.users.transferNone')}</option>
                {transferCandidates.map((u) => (
                  <option key={u.id} value={u.id}>
                    {u.name} ({u.email})
                  </option>
                ))}
              </select>
              {!transferTo && user.documentCount > 0 && (
                <span className="text-3xs block" style={{ color: 'var(--status-hallucinated)' }}>
                  {t('admin.userDetail.deleteWarn')}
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
                {t('common.cancel')}
              </button>
              <button
                type="button"
                onClick={handleDeleteUser}
                disabled={submitting}
                className="px-3 py-1.5 rounded-lg text-xs font-semibold text-white bg-red-600 hover:bg-red-500"
              >
                {submitting ? t('common.deleting') : t('admin.userDetail.confirmDelete')}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default AdminUserDetail;
