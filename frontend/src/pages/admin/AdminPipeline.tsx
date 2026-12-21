import React, { useState } from 'react';
import {
  Cpu,
  Database,
  Activity,
  Terminal,
  X,
} from 'lucide-react';
import { adminApi } from '../../services/adminApi';
import { useLiveData } from '../../hooks/useLiveData';
import { RefreshControl } from '../../components/ui/RefreshControl';
import { BackgroundJob, JobStatus } from '../../types/admin';
import { useLanguage } from '../../contexts/LanguageContext';
import type { TranslationKey } from '../../i18n';

const JOB_STATUS_KEY: Record<JobStatus, TranslationKey> = {
  pending: 'jobStatus.pending',
  processing: 'jobStatus.processing',
  running: 'jobStatus.running',
  completed: 'jobStatus.completed',
  failed: 'jobStatus.failed',
  cancelled: 'jobStatus.cancelled',
};

const HEALTH_KEY: Record<'healthy' | 'degraded' | 'offline', TranslationKey> = {
  healthy: 'health.healthy',
  degraded: 'health.degraded',
  offline: 'health.offline',
};

const isActive = (s: JobStatus) => s === 'pending' || s === 'processing' || s === 'running';

const StatusDot: React.FC<{ status: 'healthy' | 'degraded' | 'offline' }> = ({ status }) => {
  const map = {
    healthy: 'bg-emerald-400 shadow-[0_0_8px_rgba(52,211,153,0.6)]',
    degraded: 'bg-amber-400 shadow-[0_0_8px_rgba(251,191,36,0.6)]',
    offline: 'bg-red-500 shadow-[0_0_8px_rgba(239,68,68,0.6)]',
  };
  return <div className={`w-2.5 h-2.5 rounded-full ${map[status]}`} />;
};

const JobStatusPill: React.FC<{ status: JobStatus }> = ({ status }) => {
  const { t } = useLanguage();
  const map: Record<JobStatus, { bg: string; color: string; border: string }> = {
    running: {
      bg: 'rgba(59,130,246,0.1)',
      color: '#60a5fa',
      border: 'rgba(59,130,246,0.25)',
    },
    processing: {
      bg: 'rgba(59,130,246,0.1)',
      color: '#60a5fa',
      border: 'rgba(59,130,246,0.25)',
    },
    pending: {
      bg: 'var(--status-suspicious-bg)',
      color: 'var(--status-suspicious)',
      border: 'var(--status-suspicious-border)',
    },
    completed: {
      bg: 'var(--status-verified-bg)',
      color: 'var(--status-verified)',
      border: 'var(--status-verified-border)',
    },
    failed: {
      bg: 'var(--status-hallucinated-bg)',
      color: 'var(--status-hallucinated)',
      border: 'var(--status-hallucinated-border)',
    },
    cancelled: {
      bg: 'rgba(255,255,255,0.05)',
      color: 'var(--text-muted)',
      border: 'var(--border-default)',
    },
  };
  const s = map[status] || map.completed;
  return (
    <span
      className="text-2xs font-mono font-medium px-2 py-0.5 rounded-full uppercase tracking-wider"
      style={{ background: s.bg, color: s.color, border: `1px solid ${s.border}` }}
    >
      {t(JOB_STATUS_KEY[status] ?? 'jobStatus.completed')}
    </span>
  );
};

export const AdminPipeline: React.FC = () => {
  const { t, lang } = useLanguage();
  const locale = lang === 'vi' ? 'vi-VN' : 'en-US';
  const [selectedJobId, setSelectedJobId] = useState<string | null>(null);
  const [cancellingJobId, setCancellingJobId] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);

  // Poll faster (3s) while jobs are active, otherwise every 10s.
  const [fast, setFast] = useState(false);
  const { data: pipeline, error, loading, refreshing, lastUpdated, refresh } = useLiveData(
    (signal) => adminApi.getPipelineStatus(signal),
    [],
    { intervalMs: fast ? 3000 : 10000, topics: ['pipeline'] },
  );
  React.useEffect(() => {
    const hasActive = (pipeline?.activeJobs ?? 0) > 0;
    if (hasActive !== fast) setFast(hasActive);
  }, [pipeline, fast]);

  // Keep the open log modal in sync with live data
  const selectedJob: BackgroundJob | null =
    pipeline?.jobs.find((j) => j.id === selectedJobId) ?? null;

  const handleCancelJob = async (jobId: string) => {
    setCancellingJobId(jobId);
    setActionError(null);
    try {
      await adminApi.cancelJob(jobId);
      await refresh();
    } catch (e: any) {
      setActionError(e?.message || t('admin.pipeline.cancelError'));
    } finally {
      setCancellingJobId(null);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-xl font-semibold tracking-tight" style={{ color: 'var(--text-primary)' }}>
            {t('admin.pipeline.title')}
          </h1>
          <p className="text-xs mt-0.5" style={{ color: 'var(--text-muted)' }}>
            {t('admin.pipeline.subtitle')}
          </p>
        </div>

        <RefreshControl
          refreshing={refreshing}
          lastUpdated={lastUpdated}
          onRefresh={refresh}
          error={error}
          intervalSec={fast ? 3 : 10}
        />
      </div>

      {actionError && (
        <p className="text-xs" style={{ color: 'var(--status-hallucinated)' }}>⚠️ {actionError}</p>
      )}

      {loading && !pipeline ? (
        <div className="flex flex-col items-center justify-center min-h-[40vh] gap-3">
          <div
            className="w-8 h-8 rounded-full border-2 border-t-transparent animate-spin"
            style={{ borderColor: 'var(--admin-accent-border)', borderTopColor: 'var(--admin-accent)' }}
          />
          <p className="text-xs" style={{ color: 'var(--text-muted)' }}>
            {t('admin.pipeline.loading')}
          </p>
        </div>
      ) : pipeline ? (
        <>
          {/* Section 1: Internal Processing Modules */}
          <div className="space-y-3">
            <div className="flex items-center justify-between">
              <h2 className="text-xs font-semibold uppercase tracking-wider flex items-center gap-2" style={{ color: 'var(--text-secondary)' }}>
                <Cpu className="w-3.5 h-3.5" style={{ color: 'var(--text-muted)' }} /> {t('admin.pipeline.coreModules')}
              </h2>
              <span className="text-2xs font-mono" style={{ color: 'var(--text-xmuted)' }}>
                {t('admin.pipeline.healthyCount', {
                  ok: pipeline.modules.filter((m) => m.status === 'healthy').length,
                  total: pipeline.modules.length,
                })}
              </span>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
              {pipeline.modules.map((mod) => (
                <div
                  key={mod.name}
                  className="rounded-xl p-4 border flex flex-col justify-between gap-3 transition-all"
                  style={{
                    background: 'var(--bg-card)',
                    borderColor: 'var(--border-default)',
                  }}
                >
                  <div className="flex items-center justify-between">
                    <span className="font-semibold text-xs tracking-tight" style={{ color: 'var(--text-primary)' }}>
                      {mod.displayName}
                    </span>
                    <StatusDot status={mod.status} />
                  </div>

                  <div className="space-y-1.5 pt-2 border-t text-2xs" style={{ borderColor: 'var(--border-subtle)' }}>
                    <div className="flex items-center justify-between">
                      <span style={{ color: 'var(--text-muted)' }}>{t('admin.pipeline.latency')}</span>
                      <span className="font-mono" style={{ color: 'var(--text-primary)' }}>
                        {mod.latencyMs != null ? `${mod.latencyMs} ms` : 'N/A'}
                      </span>
                    </div>
                    {mod.modelLoaded !== undefined && (
                      <div className="flex items-center justify-between">
                        <span style={{ color: 'var(--text-muted)' }}>{t('admin.pipeline.model')}</span>
                        <span
                          className="font-mono font-medium"
                          style={{ color: mod.modelLoaded ? 'var(--status-verified)' : 'var(--text-muted)' }}
                        >
                          {mod.modelLoaded ? t('admin.pipeline.ready') : t('admin.pipeline.notLoaded')}
                        </span>
                      </div>
                    )}
                    <div className="flex items-center justify-between">
                      <span style={{ color: 'var(--text-muted)' }}>{t('admin.pipeline.lastCheck')}</span>
                      <span className="font-mono text-3xs" style={{ color: 'var(--text-secondary)' }}>
                        {new Date(mod.lastCheck).toLocaleTimeString(locale)}
                      </span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Section 2: External Academic Integrations */}
          <div className="space-y-3">
            <h2 className="text-xs font-semibold uppercase tracking-wider flex items-center gap-2" style={{ color: 'var(--text-secondary)' }}>
              <Database className="w-3.5 h-3.5" style={{ color: 'var(--text-muted)' }} /> {t('admin.pipeline.externalApis')}
            </h2>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              {pipeline.externalSources.map((source) => (
                <div
                  key={source.name}
                  className="rounded-xl p-4 border flex flex-col justify-between gap-3 transition-all"
                  style={{
                    background: 'var(--bg-card)',
                    borderColor: 'var(--border-default)',
                  }}
                >
                  <div className="flex items-center justify-between">
                    <div>
                      <span className="font-semibold text-xs tracking-tight block" style={{ color: 'var(--text-primary)' }}>
                        {source.displayName}
                      </span>
                      <span className="text-3xs font-mono uppercase" style={{ color: 'var(--text-muted)' }}>{source.name}</span>
                    </div>
                    <StatusDot status={source.status} />
                  </div>

                  <div className="space-y-1.5 pt-2 border-t text-2xs" style={{ borderColor: 'var(--border-subtle)' }}>
                    <div className="flex items-center justify-between">
                      <span style={{ color: 'var(--text-muted)' }}>{t('admin.pipeline.ping')}</span>
                      <span className="font-mono" style={{ color: 'var(--text-primary)' }}>
                        {source.responseTimeMs != null ? `${source.responseTimeMs} ms` : 'N/A'}
                      </span>
                    </div>
                    {source.cacheSize !== undefined && (
                      <div className="flex items-center justify-between">
                        <span style={{ color: 'var(--text-muted)' }}>{t('admin.pipeline.localCache')}</span>
                        <span className="font-mono" style={{ color: 'var(--text-secondary)' }}>
                          {t('admin.pipeline.records', { n: source.cacheSize.toLocaleString(locale) })}
                        </span>
                      </div>
                    )}
                    <div className="flex items-center justify-between">
                      <span style={{ color: 'var(--text-muted)' }}>{t('common.status')}</span>
                      <span className="font-mono font-medium" style={{ color: source.status === 'healthy' ? 'var(--status-verified)' : 'var(--status-suspicious)' }}>
                        {t(HEALTH_KEY[source.status] ?? 'health.degraded')}
                      </span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Section 3: Background Jobs Queue */}
          <div className="space-y-3">
            <div className="flex items-center justify-between">
              <h2 className="text-xs font-semibold uppercase tracking-wider flex items-center gap-2" style={{ color: 'var(--text-secondary)' }}>
                <Activity className="w-3.5 h-3.5" style={{ color: 'var(--text-muted)' }} /> {t('admin.pipeline.jobQueue', { n: pipeline.jobs.length })}
              </h2>
              <span className="text-2xs font-mono" style={{ color: 'var(--admin-accent-text)' }}>
                {t('admin.pipeline.activeRunning', { n: pipeline.activeJobs })}
              </span>
            </div>

            <div
              className="rounded-xl overflow-hidden border"
              style={{
                background: 'var(--bg-card)',
                borderColor: 'var(--border-default)',
              }}
            >
              {pipeline.jobs.length === 0 ? (
                <div className="p-8 text-center text-xs" style={{ color: 'var(--text-muted)' }}>
                  {t('admin.pipeline.noJobs')}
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
                        <th className="py-2.5 px-4">{t('admin.pipeline.col.job')}</th>
                        <th className="py-2.5 px-3">{t('admin.pipeline.col.doc')}</th>
                        <th className="py-2.5 px-3">{t('common.status')}</th>
                        <th className="py-2.5 px-3 w-40">{t('admin.pipeline.col.progress')}</th>
                        <th className="py-2.5 px-3">{t('admin.pipeline.col.started')}</th>
                        <th className="py-2.5 px-3">{t('admin.pipeline.col.duration')}</th>
                        <th className="py-2.5 px-3 text-right">{t('common.action')}</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y" style={{ borderColor: 'var(--border-subtle)' }}>
                      {pipeline.jobs.map((job) => (
                        <tr
                          key={job.id}
                          className="hover-row transition-colors"
                          style={{ color: 'var(--text-secondary)' }}
                        >
                          <td className="py-3 px-4">
                            <span className="font-mono text-2xs font-bold block" style={{ color: 'var(--text-primary)' }}>
                              {job.type}
                            </span>
                            <span className="font-mono text-3xs" style={{ color: 'var(--text-muted)' }}>{job.id}</span>
                          </td>

                          <td className="py-3 px-3">
                            <span className="font-semibold text-xs block truncate max-w-[200px]" style={{ color: 'var(--text-primary)' }}>
                              {job.documentFilename || t('admin.pipeline.systemTask')}
                            </span>
                          </td>

                          <td className="py-3 px-3">
                            <JobStatusPill status={job.status} />
                          </td>

                          <td className="py-3 px-3">
                            <div className="space-y-1">
                              <div className="flex items-center justify-between text-3xs font-mono">
                                <span>{job.progress}%</span>
                              </div>
                              <div className="w-full h-1.5 rounded-full overflow-hidden" style={{ background: 'var(--track-bg)' }}>
                                <div
                                  className={`h-full rounded-full transition-all duration-300 ${
                                    isActive(job.status)
                                      ? 'bg-blue-500 animate-pulse'
                                      : job.status === 'completed'
                                        ? 'bg-emerald-500'
                                        : 'bg-zinc-500'
                                  }`}
                                  style={{ width: `${job.progress}%` }}
                                />
                              </div>
                            </div>
                          </td>

                          <td className="py-3 px-3 font-mono text-2xs" style={{ color: 'var(--text-secondary)' }}>
                            {new Date(job.startedAt).toLocaleTimeString(locale)}
                          </td>

                          <td className="py-3 px-3 font-mono text-2xs" style={{ color: 'var(--text-secondary)' }}>
                            {job.durationMs != null ? `${(job.durationMs / 1000).toFixed(1)}s` : '—'}
                          </td>

                          <td className="py-3 px-3 text-right">
                            <div className="flex items-center justify-end gap-2">
                              <button
                                onClick={() => setSelectedJobId(job.id)}
                                className="px-2 py-1 rounded text-2xs font-semibold border hover:opacity-80 transition-all"
                                style={{
                                  background: 'var(--bg-elevated)',
                                  borderColor: 'var(--border-default)',
                                  color: 'var(--text-primary)',
                                }}
                              >
                                {t('admin.pipeline.viewLog')}
                              </button>
                              {isActive(job.status) && (
                                <button
                                  onClick={() => handleCancelJob(job.id)}
                                  disabled={cancellingJobId === job.id}
                                  className="px-2 py-1 rounded text-2xs font-semibold transition-all border hover:opacity-85"
                                  style={{
                                    background: 'var(--status-hallucinated-bg)',
                                    borderColor: 'var(--status-hallucinated-border)',
                                    color: 'var(--status-hallucinated)',
                                  }}
                                >
                                  {cancellingJobId === job.id ? t('admin.pipeline.stopping') : t('admin.pipeline.cancelJob')}
                                </button>
                              )}
                            </div>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          </div>
        </>
      ) : null}

      {/* View Job Log Modal */}
      {selectedJob && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm animate-in fade-in">
          <div
            className="w-full max-w-xl rounded-xl p-5 border space-y-4 shadow-xl"
            style={{
              background: 'var(--bg-card)',
              borderColor: 'var(--border-strong)',
            }}
          >
            <div className="flex items-center justify-between pb-3 border-b" style={{ borderColor: 'var(--border-subtle)' }}>
              <div className="flex items-center gap-2">
                <Terminal className="w-4 h-4 text-amber-400" />
                <h3 className="text-sm font-semibold" style={{ color: 'var(--text-primary)' }}>
                  {t('admin.pipeline.modalTitle', { id: selectedJob.id })}
                </h3>
              </div>
              <button
                onClick={() => setSelectedJobId(null)}
                className="p-1 rounded-lg hover:opacity-75"
                style={{ color: 'var(--text-muted)' }}
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <div className="space-y-3 text-xs">
              <div
                className="grid grid-cols-2 gap-2 p-3 rounded-lg border font-mono text-2xs"
                style={{ background: 'var(--bg-elevated)', borderColor: 'var(--border-default)' }}
              >
                <div>
                  <span className="block" style={{ color: 'var(--text-muted)' }}>{t('admin.pipeline.type')}</span>
                  <span className="font-semibold" style={{ color: 'var(--text-primary)' }}>{selectedJob.type}</span>
                </div>
                <div>
                  <span className="block" style={{ color: 'var(--text-muted)' }}>{t('common.status')}:</span>
                  <JobStatusPill status={selectedJob.status} />
                </div>
                <div>
                  <span className="block" style={{ color: 'var(--text-muted)' }}>{t('admin.pipeline.col.started')}:</span>
                  <span className="font-semibold" style={{ color: 'var(--text-primary)' }}>{new Date(selectedJob.startedAt).toLocaleString(locale)}</span>
                </div>
                <div>
                  <span className="block" style={{ color: 'var(--text-muted)' }}>{t('admin.pipeline.col.progress')}:</span>
                  <span className="font-semibold" style={{ color: 'var(--text-primary)' }}>{selectedJob.progress}%</span>
                </div>
              </div>

              {selectedJob.errorMessage ? (
                <div
                  className="p-3 rounded-lg border space-y-1"
                  style={{
                    background: 'var(--status-hallucinated-bg)',
                    borderColor: 'var(--status-hallucinated-border)',
                    color: 'var(--status-hallucinated)',
                  }}
                >
                  <span className="font-semibold text-2xs uppercase tracking-wider block">{t('admin.pipeline.errorTrace')}</span>
                  <pre className="font-mono text-3xs whitespace-pre-wrap">{selectedJob.errorMessage}</pre>
                </div>
              ) : (
                <div
                  className="p-3 rounded-lg border font-mono text-2xs space-y-1"
                  style={{ background: 'var(--bg-elevated)', borderColor: 'var(--border-default)', color: 'var(--text-secondary)' }}
                >
                  <p style={{ color: 'var(--text-muted)' }}>{t('admin.pipeline.step')} <span className="font-semibold" style={{ color: 'var(--text-primary)' }}>{selectedJob.step || '—'}</span></p>
                  <p style={{ color: selectedJob.status === 'completed' ? 'var(--status-verified)' : 'var(--text-primary)' }}>
                    {selectedJob.message || t('admin.pipeline.noMessage')}
                  </p>
                  {selectedJob.durationMs != null && (
                    <p style={{ color: 'var(--text-muted)' }}>{t('admin.pipeline.durationLabel')} {(selectedJob.durationMs / 1000).toFixed(1)}s</p>
                  )}
                  {selectedJob.documentId && (
                    <p style={{ color: 'var(--text-muted)' }}>{t('admin.pipeline.document')} {selectedJob.documentId}</p>
                  )}
                </div>
              )}
            </div>

            <div className="flex justify-end pt-2">
              <button
                onClick={() => setSelectedJobId(null)}
                className="px-4 py-1.5 rounded-lg text-xs font-medium"
                style={{ background: 'var(--bg-elevated)', color: 'var(--text-primary)' }}
              >
                {t('common.close')}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default AdminPipeline;
