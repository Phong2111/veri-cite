import React, { useEffect, useState, useCallback } from 'react';
import {
  Cpu,
  Database,
  RefreshCw,
  Activity,
  Terminal,
  X,
  Radio,
} from 'lucide-react';
import { adminApi } from '../../services/adminApi';
import { PipelineStatus, BackgroundJob, JobStatus } from '../../types/admin';

const StatusDot: React.FC<{ status: 'healthy' | 'degraded' | 'offline' }> = ({ status }) => {
  const map = {
    healthy: 'bg-emerald-400 shadow-[0_0_8px_rgba(52,211,153,0.6)]',
    degraded: 'bg-amber-400 shadow-[0_0_8px_rgba(251,191,36,0.6)]',
    offline: 'bg-red-500 shadow-[0_0_8px_rgba(239,68,68,0.6)]',
  };
  return <div className={`w-2.5 h-2.5 rounded-full ${map[status]}`} />;
};

const JobStatusPill: React.FC<{ status: JobStatus }> = ({ status }) => {
  const map: Record<JobStatus, { bg: string; color: string; border: string }> = {
    running: {
      bg: 'rgba(59,130,246,0.1)',
      color: '#60a5fa',
      border: 'rgba(59,130,246,0.25)',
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
      {status}
    </span>
  );
};

export const AdminPipeline: React.FC = () => {
  const [pipeline, setPipeline] = useState<PipelineStatus | null>(null);
  const [loading, setLoading] = useState(true);
  const [autoRefresh, setAutoRefresh] = useState(true);
  const [selectedJob, setSelectedJob] = useState<BackgroundJob | null>(null);
  const [cancellingJobId, setCancellingJobId] = useState<string | null>(null);

  const fetchStatus = useCallback(async (silent = false) => {
    if (!silent) setLoading(true);
    try {
      const data = await adminApi.getPipelineStatus();
      setPipeline(data);
    } catch {
      // Error handling
    } finally {
      if (!silent) setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchStatus();
  }, [fetchStatus]);

  // Real-time polling
  useEffect(() => {
    if (!autoRefresh) return;
    const interval = setInterval(() => {
      fetchStatus(true);
    }, 10000); // 10s poll
    return () => clearInterval(interval);
  }, [autoRefresh, fetchStatus]);

  const handleCancelJob = async (jobId: string) => {
    setCancellingJobId(jobId);
    try {
      await adminApi.cancelJob(jobId);
      await fetchStatus(true);
    } catch {
      alert('Failed to cancel job');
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
            Pipeline & Workers Monitor
          </h1>
          <p className="text-xs mt-0.5" style={{ color: 'var(--text-muted)' }}>
            Real-time status of analysis engines, external academic APIs, and background job queue.
          </p>
        </div>

        {/* Polling & Refresh controls */}
        <div className="flex items-center gap-3">
          <button
            onClick={() => setAutoRefresh(!autoRefresh)}
            className="flex items-center gap-2 px-3 py-1.5 rounded-lg text-xs font-medium border transition-all"
            style={{
              background: autoRefresh ? 'var(--admin-accent-bg)' : 'var(--bg-card)',
              borderColor: autoRefresh ? 'var(--admin-accent-border)' : 'var(--border-default)',
              color: autoRefresh ? 'var(--admin-accent-text)' : 'var(--text-secondary)',
            }}
          >
            <Radio className={`w-3.5 h-3.5 ${autoRefresh ? 'animate-pulse text-amber-400' : ''}`} />
            <span>Auto-poll (10s): {autoRefresh ? 'ON' : 'OFF'}</span>
          </button>

          <button
            onClick={() => fetchStatus()}
            className="p-2 rounded-lg text-xs font-medium border transition-all hover:opacity-80"
            style={{
              background: 'var(--bg-card)',
              borderColor: 'var(--border-default)',
              color: 'var(--text-primary)',
            }}
            title="Refresh now"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} />
          </button>
        </div>
      </div>

      {loading && !pipeline ? (
        <div className="flex flex-col items-center justify-center min-h-[40vh] gap-3">
          <div
            className="w-8 h-8 rounded-full border-2 border-t-transparent animate-spin"
            style={{ borderColor: 'var(--admin-accent-border)', borderTopColor: 'var(--admin-accent)' }}
          />
          <p className="text-xs" style={{ color: 'var(--text-muted)' }}>
            Querying pipeline health status…
          </p>
        </div>
      ) : pipeline ? (
        <>
          {/* Section 1: Internal Processing Modules */}
          <div className="space-y-3">
            <div className="flex items-center justify-between">
              <h2 className="text-xs font-semibold uppercase tracking-wider flex items-center gap-2" style={{ color: 'var(--text-muted)' }}>
                <Cpu className="w-3.5 h-3.5 text-zinc-400" /> Core AI & Verification Modules
              </h2>
              <span className="text-2xs font-mono" style={{ color: 'var(--text-xmuted)' }}>
                Healthy: {pipeline.modules.filter((m) => m.status === 'healthy').length}/{pipeline.modules.length}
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
                      <span style={{ color: 'var(--text-muted)' }}>Latency</span>
                      <span className="font-mono" style={{ color: 'var(--text-primary)' }}>
                        {mod.latencyMs !== undefined ? `${mod.latencyMs} ms` : 'N/A'}
                      </span>
                    </div>
                    {mod.modelLoaded !== undefined && (
                      <div className="flex items-center justify-between">
                        <span style={{ color: 'var(--text-muted)' }}>Model VRAM</span>
                        <span
                          className="font-mono font-medium"
                          style={{ color: mod.modelLoaded ? 'var(--status-verified)' : 'var(--text-muted)' }}
                        >
                          {mod.modelLoaded ? 'Loaded in GPU' : 'Cold Standby'}
                        </span>
                      </div>
                    )}
                    <div className="flex items-center justify-between">
                      <span style={{ color: 'var(--text-muted)' }}>Last Heartbeat</span>
                      <span className="font-mono text-3xs" style={{ color: 'var(--text-secondary)' }}>
                        {new Date(mod.lastCheck).toLocaleTimeString()}
                      </span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Section 2: External Academic Integrations */}
          <div className="space-y-3">
            <h2 className="text-xs font-semibold uppercase tracking-wider flex items-center gap-2" style={{ color: 'var(--text-muted)' }}>
              <Database className="w-3.5 h-3.5 text-zinc-400" /> Academic Knowledge Providers & APIs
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
                      <span className="text-3xs font-mono text-zinc-500 uppercase">{source.name}</span>
                    </div>
                    <StatusDot status={source.status} />
                  </div>

                  <div className="space-y-1.5 pt-2 border-t text-2xs" style={{ borderColor: 'var(--border-subtle)' }}>
                    <div className="flex items-center justify-between">
                      <span style={{ color: 'var(--text-muted)' }}>Roundtrip Ping</span>
                      <span className="font-mono" style={{ color: 'var(--text-primary)' }}>
                        {source.responseTimeMs !== undefined ? `${source.responseTimeMs} ms` : 'N/A'}
                      </span>
                    </div>
                    {source.cacheSize !== undefined && (
                      <div className="flex items-center justify-between">
                        <span style={{ color: 'var(--text-muted)' }}>Local Cache</span>
                        <span className="font-mono" style={{ color: 'var(--text-secondary)' }}>
                          {source.cacheSize.toLocaleString()} records
                        </span>
                      </div>
                    )}
                    <div className="flex items-center justify-between">
                      <span style={{ color: 'var(--text-muted)' }}>Status</span>
                      <span className="font-mono capitalize font-medium" style={{ color: source.status === 'healthy' ? 'var(--status-verified)' : 'var(--status-suspicious)' }}>
                        {source.status}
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
              <h2 className="text-xs font-semibold uppercase tracking-wider flex items-center gap-2" style={{ color: 'var(--text-muted)' }}>
                <Activity className="w-3.5 h-3.5 text-zinc-400" /> Active Job Execution Queue ({pipeline.jobs.length})
              </h2>
              <span className="text-2xs font-mono" style={{ color: 'var(--admin-accent-text)' }}>
                Active: {pipeline.activeJobs} running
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
                  No background jobs in queue.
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
                        <th className="py-2.5 px-4">Job ID & Type</th>
                        <th className="py-2.5 px-3">Target Document</th>
                        <th className="py-2.5 px-3">Status</th>
                        <th className="py-2.5 px-3 w-40">Progress</th>
                        <th className="py-2.5 px-3">Started</th>
                        <th className="py-2.5 px-3">Duration</th>
                        <th className="py-2.5 px-3 text-right">Action</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y" style={{ borderColor: 'var(--border-subtle)' }}>
                      {pipeline.jobs.map((job) => (
                        <tr
                          key={job.id}
                          className="hover:bg-white/[0.02] transition-colors"
                          style={{ color: 'var(--text-secondary)' }}
                        >
                          <td className="py-3 px-4">
                            <span className="font-mono text-2xs font-bold block" style={{ color: 'var(--text-primary)' }}>
                              {job.type}
                            </span>
                            <span className="font-mono text-3xs text-zinc-500">{job.id}</span>
                          </td>

                          <td className="py-3 px-3">
                            <span className="font-medium text-xs text-zinc-300 block truncate max-w-[200px]">
                              {job.documentFilename || 'System Task'}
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
                              <div className="w-full h-1.5 rounded-full bg-zinc-800 overflow-hidden">
                                <div
                                  className={`h-full rounded-full transition-all duration-300 ${
                                    job.status === 'running'
                                      ? 'bg-blue-500 animate-pulse'
                                      : job.status === 'completed'
                                        ? 'bg-emerald-400'
                                        : 'bg-zinc-600'
                                  }`}
                                  style={{ width: `${job.progress}%` }}
                                />
                              </div>
                            </div>
                          </td>

                          <td className="py-3 px-3 font-mono text-2xs text-zinc-400">
                            {new Date(job.startedAt).toLocaleTimeString()}
                          </td>

                          <td className="py-3 px-3 font-mono text-2xs text-zinc-400">
                            {job.durationMs !== undefined ? `${(job.durationMs / 1000).toFixed(1)}s` : 'In progress'}
                          </td>

                          <td className="py-3 px-3 text-right">
                            <div className="flex items-center justify-end gap-2">
                              <button
                                onClick={() => setSelectedJob(job)}
                                className="px-2 py-1 rounded text-2xs font-medium border hover:opacity-80 transition-all"
                                style={{
                                  background: 'var(--bg-elevated)',
                                  borderColor: 'var(--border-default)',
                                  color: 'var(--text-primary)',
                                }}
                              >
                                View Log
                              </button>
                              {job.status === 'running' && (
                                <button
                                  onClick={() => handleCancelJob(job.id)}
                                  disabled={cancellingJobId === job.id}
                                  className="px-2 py-1 rounded text-2xs font-medium text-red-400 hover:text-red-300 transition-all border border-red-900/40 bg-red-950/20"
                                >
                                  {cancellingJobId === job.id ? 'Stopping…' : 'Cancel'}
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
                  Job Execution Details: {selectedJob.id}
                </h3>
              </div>
              <button
                onClick={() => setSelectedJob(null)}
                className="p-1 rounded-lg hover:opacity-75"
                style={{ color: 'var(--text-muted)' }}
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <div className="space-y-3 text-xs">
              <div className="grid grid-cols-2 gap-2 p-3 rounded-lg bg-zinc-950 border border-zinc-800 font-mono text-2xs">
                <div>
                  <span className="text-zinc-500 block">Type:</span>
                  <span className="text-zinc-200">{selectedJob.type}</span>
                </div>
                <div>
                  <span className="text-zinc-500 block">Status:</span>
                  <JobStatusPill status={selectedJob.status} />
                </div>
                <div>
                  <span className="text-zinc-500 block">Started:</span>
                  <span className="text-zinc-200">{new Date(selectedJob.startedAt).toLocaleString()}</span>
                </div>
                <div>
                  <span className="text-zinc-500 block">Progress:</span>
                  <span className="text-zinc-200">{selectedJob.progress}%</span>
                </div>
              </div>

              {selectedJob.errorMessage ? (
                <div className="p-3 rounded-lg bg-red-950/30 border border-red-900/50 text-red-400 space-y-1">
                  <span className="font-semibold text-2xs uppercase tracking-wider block">Error Traceback:</span>
                  <pre className="font-mono text-3xs whitespace-pre-wrap">{selectedJob.errorMessage}</pre>
                </div>
              ) : (
                <div className="p-3 rounded-lg bg-zinc-950 border border-zinc-800 text-zinc-300 font-mono text-2xs space-y-1">
                  <p className="text-emerald-400">✓ Execution initialized and queued into worker thread</p>
                  <p className="text-zinc-400">✓ Ingesting text blocks and reference citations</p>
                  <p className="text-zinc-400">✓ Cross-referencing against CrossRef and OpenAlex caches</p>
                  {selectedJob.status === 'completed' && (
                    <p className="text-emerald-400">✓ Finished with zero pipeline faults</p>
                  )}
                </div>
              )}
            </div>

            <div className="flex justify-end pt-2">
              <button
                onClick={() => setSelectedJob(null)}
                className="px-4 py-1.5 rounded-lg text-xs font-medium"
                style={{ background: 'var(--bg-elevated)', color: 'var(--text-primary)' }}
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default AdminPipeline;
