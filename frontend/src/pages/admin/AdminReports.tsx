import React, { useEffect, useState } from 'react';
import {
  Search,
  Filter,
  ExternalLink,
  ShieldCheck,
  Edit3,
  X,
  Check,
  FileText,
  User as UserIcon,
} from 'lucide-react';
import { adminApi } from '../../services/adminApi';
import { FlaggedCitation } from '../../types/admin';
import { Link } from 'react-router-dom';
import { useLiveData } from '../../hooks/useLiveData';
import { RefreshControl } from '../../components/ui/RefreshControl';
import { useLanguage } from '../../contexts/LanguageContext';
import { citationStatusLabel } from '../../i18n';

const StatusPill: React.FC<{ status: string }> = ({ status }) => {
  const { lang } = useLanguage();
  const map: Record<string, { bg: string; color: string; border: string }> = {
    VERIFIED: {
      bg: 'var(--status-verified-bg)',
      color: 'var(--status-verified)',
      border: 'var(--status-verified-border)',
    },
    SUSPICIOUS: {
      bg: 'var(--status-suspicious-bg)',
      color: 'var(--status-suspicious)',
      border: 'var(--status-suspicious-border)',
    },
    HALLUCINATED: {
      bg: 'var(--status-hallucinated-bg)',
      color: 'var(--status-hallucinated)',
      border: 'var(--status-hallucinated-border)',
    },
    UNVERIFIABLE: {
      bg: 'rgba(255,255,255,0.05)',
      color: 'var(--text-muted)',
      border: 'var(--border-default)',
    },
  };
  const s = map[status] || map.UNVERIFIABLE;
  return (
    <span
      className="text-2xs font-semibold px-2 py-0.5 rounded-full uppercase tracking-wider"
      style={{ background: s.bg, color: s.color, border: `1px solid ${s.border}` }}
    >
      {citationStatusLabel(lang, status)}
    </span>
  );
};

export const AdminReports: React.FC = () => {
  const { lang, t } = useLanguage();
  const [search, setSearch] = useState('');
  const [debouncedSearch, setDebouncedSearch] = useState('');
  useEffect(() => {
    const t = setTimeout(() => setDebouncedSearch(search.trim()), 300);
    return () => clearTimeout(t);
  }, [search]);
  const [statusFilter, setStatusFilter] = useState<'all' | 'SUSPICIOUS' | 'HALLUCINATED'>('all');
  const [overrideFilter, setOverrideFilter] = useState<'all' | 'pending' | 'overridden'>('all');

  // Override Modal
  const [selectedCitation, setSelectedCitation] = useState<FlaggedCitation | null>(null);
  const [newStatus, setNewStatus] = useState<string>('VERIFIED');
  const [reason, setReason] = useState<string>('');
  const [submitting, setSubmitting] = useState<boolean>(false);
  const [toastMessage, setToastMessage] = useState<string | null>(null);

  const [actionError, setActionError] = useState<string | null>(null);

  const { data, error, loading, refreshing, lastUpdated, refresh } = useLiveData<FlaggedCitation[]>(
    (signal) =>
      adminApi.getFlaggedCitations(
        { status: statusFilter, override: overrideFilter, search: debouncedSearch },
        signal
      ),
    [statusFilter, overrideFilter, debouncedSearch],
    { intervalMs: 15000, enabled: !selectedCitation, topics: ['documents'] }
  );
  const citations = data ?? [];
  const filteredCitations = citations;

  const triggerToast = (msg: string) => {
    setToastMessage(msg);
    setTimeout(() => setToastMessage(null), 3500);
  };

  const openOverrideModal = (citation: FlaggedCitation) => {
    setSelectedCitation(citation);
    setNewStatus(citation.override ? citation.override.newStatus : 'VERIFIED');
    setReason(citation.override ? citation.override.reason : '');
  };

  const handleSaveOverride = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedCitation || !reason.trim()) return;

    setSubmitting(true);
    setActionError(null);
    try {
      await adminApi.overrideCitation(selectedCitation.id, {
        newStatus,
        reason: reason.trim(),
      });

      setSelectedCitation(null);
      triggerToast(t('admin.reports.savedToast', { id: selectedCitation.id }));
      refresh();
    } catch (err) {
      setActionError(err instanceof Error ? err.message : 'Failed to save citation override');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Toast Alert */}
      {toastMessage && (
        <div
          className="flex items-center gap-2 px-4 py-2.5 rounded-xl text-xs font-medium border shadow-sm animate-in fade-in"
          style={{
            background: 'var(--status-verified-bg)',
            borderColor: 'var(--status-verified-border)',
            color: 'var(--status-verified)',
          }}
        >
          <Check className="w-4 h-4 shrink-0" />
          <span>{toastMessage}</span>
        </div>
      )}

      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-xl font-semibold tracking-tight" style={{ color: 'var(--text-primary)' }}>
            {t('admin.reports.title')}
          </h1>
          <p className="text-xs mt-0.5" style={{ color: 'var(--text-muted)' }}>
            {t('admin.reports.subtitle')}
          </p>
        </div>
        <div className="flex items-center gap-3 flex-wrap">
          <RefreshControl
            refreshing={refreshing}
            lastUpdated={lastUpdated}
            onRefresh={refresh}
            error={error}
            intervalSec={15}
          />
          <div
            className="px-3 py-1.5 rounded-lg text-xs font-medium flex items-center gap-2"
            style={{
              background: 'var(--bg-card)',
              border: '1px solid var(--border-default)',
              color: 'var(--text-secondary)',
            }}
          >
            <ShieldCheck className="w-4 h-4 text-amber-400" />
            <span>{t('admin.reports.totalFlagged')} <strong style={{ color: 'var(--text-primary)' }}>{citations.length}</strong></span>
          </div>
        </div>
      </div>

      {error && (
        <div
          className="px-4 py-2.5 rounded-xl text-xs border"
          style={{
            background: 'var(--status-hallucinated-bg)',
            borderColor: 'var(--status-hallucinated-border)',
            color: 'var(--status-hallucinated)',
          }}
        >
          {error}
        </div>
      )}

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
            placeholder={t('admin.reports.searchPlaceholder')}
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full pl-9 pr-3 py-1.5 rounded-lg text-xs outline-none"
            style={{
              background: 'var(--bg-elevated)',
              border: '1px solid var(--border-subtle)',
              color: 'var(--text-primary)',
            }}
          />
        </div>

        <div className="flex items-center gap-2 w-full sm:w-auto flex-wrap">
          <div className="flex items-center gap-1.5 text-xs" style={{ color: 'var(--text-secondary)' }}>
            <Filter className="w-3.5 h-3.5" />
            <span>{t('common.status')}:</span>
          </div>
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value as any)}
            className="px-2.5 py-1.5 rounded-lg text-xs outline-none"
            style={{
              background: 'var(--bg-elevated)',
              border: '1px solid var(--border-subtle)',
              color: 'var(--text-primary)',
            }}
          >
            <option value="all">{t('admin.reports.allStatuses')}</option>
            <option value="SUSPICIOUS">{t('admin.reports.suspiciousOnly')}</option>
            <option value="HALLUCINATED">{t('admin.reports.hallucinatedOnly')}</option>
          </select>

          <select
            value={overrideFilter}
            onChange={(e) => setOverrideFilter(e.target.value as any)}
            className="px-2.5 py-1.5 rounded-lg text-xs outline-none"
            style={{
              background: 'var(--bg-elevated)',
              border: '1px solid var(--border-subtle)',
              color: 'var(--text-primary)',
            }}
          >
            <option value="all">{t('admin.reports.allVerdicts')}</option>
            <option value="pending">{t('admin.reports.pendingReview')}</option>
            <option value="overridden">{t('admin.reports.overridden')}</option>
          </select>
        </div>
      </div>

      {/* Flagged Citations Table */}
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
              {t('admin.reports.loading')}
            </p>
          </div>
        ) : filteredCitations.length === 0 ? (
          <div className="p-12 text-center text-xs" style={{ color: 'var(--text-muted)' }}>
            {t('admin.reports.empty')}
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
                  <th className="py-2.5 px-4">{t('admin.reports.col.citation')}</th>
                  <th className="py-2.5 px-3">{t('admin.reports.col.docOwner')}</th>
                  <th className="py-2.5 px-3">{t('admin.reports.col.aiVerdict')}</th>
                  <th className="py-2.5 px-3">{t('admin.reports.col.confidence')}</th>
                  <th className="py-2.5 px-3">{t('admin.reports.col.adminReview')}</th>
                  <th className="py-2.5 px-3 text-right">{t('common.action')}</th>
                </tr>
              </thead>
              <tbody className="divide-y" style={{ borderColor: 'var(--border-subtle)' }}>
                {filteredCitations.map((citation) => (
                  <tr
                    key={citation.id}
                    className="hover-row transition-colors"
                    style={{ color: 'var(--text-secondary)' }}
                  >
                    {/* Citation snippet */}
                    <td className="py-3 px-4 max-w-sm">
                      <p className="font-mono text-2xs leading-relaxed line-clamp-2" style={{ color: 'var(--text-primary)' }}>
                        "{citation.citationText}"
                      </p>
                      <span className="text-3xs font-mono mt-0.5 block" style={{ color: 'var(--text-muted)' }}>
                        ID: {citation.id}
                      </span>
                    </td>

                    {/* Document & Owner */}
                    <td className="py-3 px-3">
                      <div className="space-y-1">
                        <Link
                          to={`/reports/${citation.documentId}`}
                          className="font-semibold text-xs flex items-center gap-1.5 hover:underline"
                          style={{ color: 'var(--text-primary)' }}
                        >
                          <FileText className="w-3.5 h-3.5 shrink-0" style={{ color: 'var(--text-muted)' }} />
                          <span className="truncate max-w-[160px]">{citation.documentFilename}</span>
                          <ExternalLink className="w-3 h-3 shrink-0" style={{ color: 'var(--text-muted)' }} />
                        </Link>
                        <div className="flex items-center gap-1 text-2xs" style={{ color: 'var(--text-muted)' }}>
                          <UserIcon className="w-3 h-3" />
                          <span>{citation.owner.name}</span>
                        </div>
                      </div>
                    </td>

                    {/* AI Status */}
                    <td className="py-3 px-3">
                      <StatusPill status={citation.status} />
                    </td>

                    {/* Confidence */}
                    <td className="py-3 px-3">
                      <div className="flex items-center gap-2">
                        <div className="w-12 h-1.5 rounded-full overflow-hidden" style={{ background: 'var(--track-bg)' }}>
                          <div
                            className="h-full rounded-full"
                            style={{
                              width: `${Math.round(citation.confidence * 100)}%`,
                              background:
                                citation.confidence > 0.8
                                  ? 'var(--status-hallucinated)'
                                  : 'var(--status-suspicious)',
                            }}
                          />
                        </div>
                        <span className="font-mono text-2xs font-semibold" style={{ color: 'var(--text-primary)' }}>
                          {Math.round(citation.confidence * 100)}%
                        </span>
                      </div>
                    </td>

                    {/* Override status */}
                    <td className="py-3 px-3">
                      {citation.override ? (
                        <div className="space-y-1">
                          <div className="flex items-center gap-1.5">
                            <span
                              className="text-3xs px-1.5 py-0.5 rounded font-mono font-semibold border"
                              style={{
                                background: 'var(--status-verified-bg)',
                                borderColor: 'var(--status-verified-border)',
                                color: 'var(--status-verified)',
                              }}
                            >
                              {t('admin.reports.overriddenTag')}
                            </span>
                            <span className="text-2xs font-mono font-semibold" style={{ color: 'var(--text-primary)' }}>
                              → {citationStatusLabel(lang, citation.override.newStatus)}
                            </span>
                          </div>
                          <p
                            className="text-3xs italic line-clamp-1 max-w-[180px]"
                            style={{ color: 'var(--text-muted)' }}
                            title={citation.override.reason}
                          >
                            "{citation.override.reason}"
                          </p>
                        </div>
                      ) : (
                        <span className="text-2xs italic" style={{ color: 'var(--text-muted)' }}>{t('admin.reports.noOverride')}</span>
                      )}
                    </td>

                    {/* Action */}
                    <td className="py-3 px-3 text-right">
                      <button
                        onClick={() => openOverrideModal(citation)}
                        className="px-2.5 py-1.5 rounded-lg text-xs font-medium inline-flex items-center gap-1.5 transition-all hover:opacity-90"
                        style={{
                          background: citation.override ? 'var(--bg-elevated)' : 'var(--admin-accent-bg)',
                          border: `1px solid ${citation.override ? 'var(--border-default)' : 'var(--admin-accent-border)'}`,
                          color: citation.override ? 'var(--text-primary)' : 'var(--admin-accent-text)',
                        }}
                      >
                        <Edit3 className="w-3.5 h-3.5" />
                        {citation.override ? t('admin.reports.editOverrideBtn') : t('admin.reports.overrideBtn')}
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Override Modal */}
      {selectedCitation && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm animate-in fade-in">
          <div
            className="w-full max-w-lg rounded-xl p-5 border space-y-4 shadow-xl"
            style={{
              background: 'var(--bg-card)',
              borderColor: 'var(--border-strong)',
            }}
          >
            {/* Modal Header */}
            <div className="flex items-center justify-between pb-3 border-b" style={{ borderColor: 'var(--border-subtle)' }}>
              <div className="flex items-center gap-2">
                <ShieldCheck className="w-4 h-4 text-amber-400" />
                <h3 className="text-sm font-semibold" style={{ color: 'var(--text-primary)' }}>
                  {t('admin.reports.modalTitle')}
                </h3>
              </div>
              <button
                onClick={() => setSelectedCitation(null)}
                className="p-1 rounded-lg hover:opacity-75"
                style={{ color: 'var(--text-muted)' }}
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            {/* Citation Context */}
            <div
              className="p-3 rounded-lg space-y-2"
              style={{ background: 'var(--bg-elevated)', border: '1px solid var(--border-subtle)' }}
            >
              <div className="flex items-center justify-between text-2xs" style={{ color: 'var(--text-muted)' }}>
                <span>{t('dash.col.document')}: <strong style={{ color: 'var(--text-primary)' }}>{selectedCitation.documentFilename}</strong></span>
                <span>{t('admin.reports.currentAi')} <strong style={{ color: 'var(--admin-accent-text)' }}>{citationStatusLabel(lang, selectedCitation.status)}</strong></span>
              </div>
              <p className="text-xs font-mono leading-relaxed line-clamp-3" style={{ color: 'var(--text-primary)' }}>
                "{selectedCitation.citationText}"
              </p>
            </div>

            <form onSubmit={handleSaveOverride} className="space-y-4">
              {/* New Status Selection */}
              <div className="space-y-1.5">
                <label className="text-xs font-medium" style={{ color: 'var(--text-secondary)' }}>
                  {t('admin.reports.newVerdictLabel')}
                </label>
                <select
                  value={newStatus}
                  onChange={(e) => setNewStatus(e.target.value)}
                  className="w-full px-3 py-2 rounded-lg text-xs outline-none"
                  style={{
                    background: 'var(--bg-elevated)',
                    border: '1px solid var(--border-default)',
                    color: 'var(--text-primary)',
                  }}
                >
                  <option value="VERIFIED">{t('admin.reports.optVerified')}</option>
                  <option value="SUSPICIOUS">{t('admin.reports.optSuspicious')}</option>
                  <option value="HALLUCINATED">{t('admin.reports.optHallucinated')}</option>
                  <option value="UNVERIFIABLE">{t('admin.reports.optUnverifiable')}</option>
                </select>
              </div>

              {/* Justification / Audit Reason */}
              <div className="space-y-1.5">
                <label className="text-xs font-medium flex items-center justify-between" style={{ color: 'var(--text-secondary)' }}>
                  <span>{t('admin.reports.reasonLabel')}</span>
                  <span className="text-3xs" style={{ color: 'var(--text-muted)' }}>{t('admin.reports.reasonAuditNote')}</span>
                </label>
                <textarea
                  required
                  rows={3}
                  value={reason}
                  onChange={(e) => setReason(e.target.value)}
                  placeholder={t('admin.reports.reasonPlaceholder')}
                  className="w-full px-3 py-2 rounded-lg text-xs outline-none resize-none"
                  style={{
                    background: 'var(--bg-elevated)',
                    border: '1px solid var(--border-default)',
                    color: 'var(--text-primary)',
                  }}
                />
              </div>

              {actionError && (
                <p className="text-xs" style={{ color: 'var(--status-hallucinated)' }}>{actionError}</p>
              )}

              {/* Modal Actions */}
              <div className="flex items-center justify-end gap-2 pt-3 border-t" style={{ borderColor: 'var(--border-subtle)' }}>
                <button
                  type="button"
                  onClick={() => setSelectedCitation(null)}
                  className="px-3 py-1.5 rounded-lg text-xs font-medium"
                  style={{ background: 'var(--bg-elevated)', color: 'var(--text-secondary)' }}
                >
                  {t('common.cancel')}
                </button>
                <button
                  type="submit"
                  disabled={submitting || !reason.trim()}
                  className="px-4 py-1.5 rounded-lg text-xs font-semibold flex items-center gap-1.5 transition-all"
                  style={{
                    background: 'var(--admin-accent)',
                    color: '#000',
                    opacity: submitting || !reason.trim() ? 0.6 : 1,
                  }}
                >
                  {submitting ? t('admin.reports.applying') : t('admin.reports.confirmBtn')}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default AdminReports;
