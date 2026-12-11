import React from 'react';
import { useNavigate } from 'react-router-dom';
import { useLiveData } from '../../hooks/useLiveData';
import { RefreshControl } from '../../components/ui/RefreshControl';
import {
  Users,
  FileText,
  BookOpen,
  TrendingUp,
  AlertTriangle,
  Activity,
  AlertCircle,
} from 'lucide-react';
import {
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from 'recharts';
import { adminApi } from '../../services/adminApi';
import { PipelineStatus, SystemStats } from '../../types/admin';
import { useLanguage } from '../../contexts/LanguageContext';

// ─── KPI Card ──────────────────────────────────────────────────────────────────
const KpiCard: React.FC<{
  label: string;
  value: string | number;
  icon: React.ReactNode;
  trend?: string;
  accent?: boolean;
}> = ({ label, value, icon, trend, accent }) => (
  <div
    className="rounded-xl p-4 flex flex-col gap-3 transition-all"
    style={{
      background: 'var(--bg-card)',
      border: `1px solid ${accent ? 'var(--admin-accent-border)' : 'var(--border-default)'}`,
    }}
  >
    <div className="flex items-center justify-between">
      <span className="text-xs font-medium" style={{ color: 'var(--text-muted)' }}>
        {label}
      </span>
      <div
        className="w-7 h-7 rounded-lg flex items-center justify-center"
        style={{
          background: accent ? 'var(--admin-accent-bg)' : 'rgba(255,255,255,0.04)',
          color: accent ? 'var(--admin-accent)' : 'var(--text-secondary)',
        }}
      >
        {icon}
      </div>
    </div>
    <p
      className="text-2xl font-semibold tracking-tight"
      style={{ color: accent ? 'var(--admin-accent-text)' : 'var(--text-primary)' }}
    >
      {value}
    </p>
    {trend && (
      <p className="text-2xs" style={{ color: 'var(--text-xmuted)' }}>
        {trend}
      </p>
    )}
  </div>
);

// ─── Status Dot ────────────────────────────────────────────────────────────────
const StatusDot: React.FC<{ status: 'healthy' | 'degraded' | 'offline' }> = ({ status }) => {
  const color =
    status === 'healthy'
      ? 'var(--status-verified)'
      : status === 'degraded'
        ? 'var(--status-suspicious)'
        : 'var(--status-hallucinated)';
  return (
    <span
      className="inline-block w-1.5 h-1.5 rounded-full flex-shrink-0"
      style={{ background: color, boxShadow: `0 0 4px ${color}` }}
    />
  );
};

// ─── Custom Tooltip ────────────────────────────────────────────────────────────
const CustomTooltip: React.FC<{ active?: boolean; payload?: { value: number; name: string }[]; label?: string; unitFn: (n: number) => string }> = ({
  active,
  payload,
  label,
  unitFn,
}) => {
  if (!active || !payload?.length) return null;
  return (
    <div
      className="rounded-lg px-3 py-2 text-xs"
      style={{
        background: 'var(--bg-elevated)',
        border: '1px solid var(--border-default)',
        color: 'var(--text-primary)',
      }}
    >
      <p style={{ color: 'var(--text-muted)' }}>{label}</p>
      {payload.map((p, i) => (
        <p key={i} className="font-medium">
          {unitFn(p.value)}
        </p>
      ))}
    </div>
  );
};

// ─── Main Component ────────────────────────────────────────────────────────────
export const AdminDashboard: React.FC = () => {
  const navigate = useNavigate();
  const { t } = useLanguage();
  const { data, error, loading, refreshing, lastUpdated, refresh } = useLiveData<{
    stats: SystemStats;
    pipeline: PipelineStatus | null;
  }>(
    async (signal) => {
      const [stats, pipeline] = await Promise.all([
        adminApi.getSystemStats(signal),
        adminApi.getPipelineStatus(signal).catch(() => null),
      ]);
      return { stats, pipeline };
    },
    [],
    { intervalMs: 15_000, topics: ['documents', 'users', 'pipeline'] },
  );
  const stats: SystemStats | null = data?.stats ?? null;
  const pipeline = data?.pipeline ?? null;

  const pieData = stats
    ? [
        { name: t('status.VERIFIED'), value: stats.citationBreakdown.verified, color: 'var(--status-verified)' },
        { name: t('status.SUSPICIOUS'), value: stats.citationBreakdown.suspicious, color: 'var(--status-suspicious)' },
        { name: t('status.HALLUCINATED'), value: stats.citationBreakdown.hallucinated, color: 'var(--status-hallucinated)' },
        { name: t('status.UNVERIFIABLE'), value: stats.citationBreakdown.unverifiable, color: 'var(--status-unverifiable)' },
      ].filter((d) => d.value > 0)
    : [];

  const getIntegrityColor = (score: number) =>
    score >= 80
      ? 'var(--status-verified)'
      : score >= 65
        ? 'var(--status-suspicious)'
        : 'var(--status-hallucinated)';

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-end justify-between gap-4">
        <div>
          <p className="text-xs font-medium mb-0.5" style={{ color: 'var(--admin-accent-muted)' }}>
            {t('admin.dash.eyebrow')}
          </p>
          <h1 className="text-2xl font-semibold tracking-tight" style={{ color: 'var(--text-primary)' }}>
            {t('admin.dash.title')}
          </h1>
        </div>
        <RefreshControl
          refreshing={refreshing}
          lastUpdated={lastUpdated}
          onRefresh={refresh}
          error={error}
          intervalSec={15}
        />
      </div>

      {error && !stats && (
        <div
          className="rounded-xl p-4 flex items-center gap-2 text-xs"
          style={{ background: 'var(--bg-card)', border: '1px solid var(--status-hallucinated)', color: 'var(--text-primary)' }}
        >
          <AlertCircle className="w-4 h-4" style={{ color: 'var(--status-hallucinated)' }} />
          {error}
        </div>
      )}

      {loading && !stats ? (
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          {[...Array(4)].map((_, i) => (
            <div
              key={i}
              className="rounded-xl h-28 animate-pulse"
              style={{ background: 'var(--bg-card)', border: '1px solid var(--border-subtle)' }}
            />
          ))}
        </div>
      ) : stats ? (
        <>
          {/* ── KPI Row ── */}
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
            <KpiCard
              label={t('admin.dash.totalUsers')}
              value={stats.totalUsers}
              icon={<Users className="w-3.5 h-3.5" />}
              trend={t('admin.dash.acrossRoles')}
            />
            <KpiCard
              label={t('admin.dash.totalDocs')}
              value={stats.totalDocuments}
              icon={<FileText className="w-3.5 h-3.5" />}
              trend={t('admin.dash.allTime')}
            />
            <KpiCard
              label={t('admin.dash.citationsAnalyzed')}
              value={stats.totalCitations}
              icon={<BookOpen className="w-3.5 h-3.5" />}
              trend={t('admin.dash.processedByAi')}
            />
            <KpiCard
              label={t('admin.dash.avgIntegrity')}
              value={`${stats.avgIntegrityScore.toFixed(1)}`}
              icon={<TrendingUp className="w-3.5 h-3.5" />}
              trend={t('admin.dash.systemWideAvg')}
              accent
            />
          </div>

          {/* ── Charts Row ── */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
            {/* Citation breakdown donut */}
            <div
              className="rounded-xl p-5"
              style={{ background: 'var(--bg-card)', border: '1px solid var(--border-default)' }}
            >
              <p className="text-sm font-medium mb-4" style={{ color: 'var(--text-primary)' }}>
                {t('admin.dash.citationBreakdown')}
              </p>
              <div className="flex items-center gap-6">
                <ResponsiveContainer width={160} height={160}>
                  <PieChart>
                    <Pie
                      data={pieData}
                      cx="50%"
                      cy="50%"
                      innerRadius={48}
                      outerRadius={72}
                      paddingAngle={3}
                      dataKey="value"
                      strokeWidth={0}
                    >
                      {pieData.map((entry, index) => (
                        <Cell key={index} fill={entry.color} />
                      ))}
                    </Pie>
                  </PieChart>
                </ResponsiveContainer>
                <div className="flex flex-col gap-2 flex-1">
                  {pieData.map((d) => (
                    <div key={d.name} className="flex items-center gap-2">
                      <span
                        className="w-2 h-2 rounded-full flex-shrink-0"
                        style={{ background: d.color }}
                      />
                      <span className="text-xs flex-1" style={{ color: 'var(--text-secondary)' }}>
                        {d.name}
                      </span>
                      <span className="text-xs font-medium tabular-nums" style={{ color: 'var(--text-primary)' }}>
                        {d.value}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            </div>

            {/* Upload trend area chart */}
            <div
              className="rounded-xl p-5"
              style={{ background: 'var(--bg-card)', border: '1px solid var(--border-default)' }}
            >
              <p className="text-sm font-medium mb-4" style={{ color: 'var(--text-primary)' }}>
                {t('admin.dash.uploadActivity')}
              </p>
              <ResponsiveContainer width="100%" height={160}>
                <AreaChart data={stats.uploadTrend} margin={{ top: 0, right: 0, bottom: 0, left: -20 }}>
                  <defs>
                    <linearGradient id="adminUploadGrad" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="var(--admin-accent)" stopOpacity={0.2} />
                      <stop offset="95%" stopColor="var(--admin-accent)" stopOpacity={0} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="var(--border-subtle)" vertical={false} />
                  <XAxis
                    dataKey="date"
                    tick={{ fontSize: 10, fill: 'var(--text-muted)' }}
                    axisLine={false}
                    tickLine={false}
                  />
                  <YAxis
                    tick={{ fontSize: 10, fill: 'var(--text-muted)' }}
                    axisLine={false}
                    tickLine={false}
                    allowDecimals={false}
                  />
                  <Tooltip content={<CustomTooltip unitFn={(n) => t('admin.dash.uploadsCount', { n })} />} />
                  <Area
                    type="monotone"
                    dataKey="count"
                    stroke="var(--admin-accent)"
                    strokeWidth={2}
                    fill="url(#adminUploadGrad)"
                    dot={{ r: 3, fill: 'var(--admin-accent)', strokeWidth: 0 }}
                    activeDot={{ r: 5, fill: 'var(--admin-accent)' }}
                  />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* ── Bottom Row ── */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
            {/* System Status */}
            <div
              className="rounded-xl p-5"
              style={{ background: 'var(--bg-card)', border: '1px solid var(--border-default)' }}
            >
              <div className="flex items-center justify-between mb-4">
                <p className="text-sm font-medium" style={{ color: 'var(--text-primary)' }}>
                  {t('admin.dash.systemStatus')}
                </p>
                <button
                  onClick={() => navigate('/admin/pipeline')}
                  className="text-2xs font-medium transition-colors"
                  style={{ color: 'var(--admin-accent-text)' }}
                >
                  {t('admin.dash.viewPipeline')}
                </button>
              </div>
              <div className="space-y-2">
                {(pipeline?.modules ?? []).map((module) => (
                  <div key={module.name} className="flex items-center gap-2">
                    <StatusDot status={module.status} />
                    <span className="text-xs flex-1" style={{ color: 'var(--text-secondary)' }}>
                      {module.displayName}
                    </span>
                    <span
                      className="text-2xs font-medium"
                      style={{
                        color:
                          module.status === 'healthy'
                            ? 'var(--status-verified)'
                            : module.status === 'degraded'
                              ? 'var(--status-suspicious)'
                              : 'var(--status-hallucinated)',
                      }}
                    >
                      {module.status === 'healthy'
                        ? t('health.healthy')
                        : module.status === 'degraded'
                          ? t('health.degraded')
                          : t('health.offline')}
                    </span>
                  </div>
                ))}
                {!pipeline && (
                  <p className="text-xs" style={{ color: 'var(--text-muted)' }}>
                    {t('admin.dash.pipelineUnavailable')}
                  </p>
                )}
                <div
                  className="mt-3 pt-3 flex items-center gap-2"
                  style={{ borderTop: '1px solid var(--border-subtle)' }}
                >
                  <Activity className="w-3.5 h-3.5" style={{ color: 'var(--admin-accent)' }} />
                  <span className="text-xs" style={{ color: 'var(--text-secondary)' }}>
                    {pipeline ? t('admin.dash.activeJobs', { n: pipeline.activeJobs }) : '—'}
                  </span>
                </div>
              </div>
            </div>

            {/* Recent Issues */}
            <div
              className="rounded-xl p-5"
              style={{ background: 'var(--bg-card)', border: '1px solid var(--border-default)' }}
            >
              <div className="flex items-center justify-between mb-4">
                <p className="text-sm font-medium" style={{ color: 'var(--text-primary)' }}>
                  {t('admin.dash.recentIssues')}
                </p>
                <button
                  onClick={() => navigate('/admin/documents')}
                  className="text-2xs font-medium transition-colors"
                  style={{ color: 'var(--admin-accent-text)' }}
                >
                  {t('common.viewAll')} →
                </button>
              </div>
              <div className="space-y-2">
                {stats.recentIssues.map((doc) => (
                  <button
                    key={doc.id}
                    type="button"
                    onClick={() => navigate(`/reports/${doc.id}`)}
                    className="w-full text-left flex items-center gap-3 rounded-lg px-3 py-2 transition-colors hover:bg-white/[0.04]"
                    style={{ background: 'var(--bg-elevated)', border: '1px solid var(--border-subtle)' }}
                  >
                    <AlertTriangle className="w-3.5 h-3.5 flex-shrink-0" style={{ color: getIntegrityColor(doc.integrityScore) }} />
                    <div className="flex-1 min-w-0">
                      <p className="text-xs font-medium truncate" style={{ color: 'var(--text-primary)' }}>
                        {doc.filename}
                      </p>
                      <p className="text-2xs" style={{ color: 'var(--text-muted)' }}>
                        {doc.owner?.name ?? t('common.orphan')} · {t('docs.citationsCount', { n: doc.totalCitations })}
                      </p>
                    </div>
                    <span
                      className="text-xs font-semibold tabular-nums"
                      style={{ color: getIntegrityColor(doc.integrityScore) }}
                    >
                      {doc.integrityScore === 0 ? '–' : doc.integrityScore}
                    </span>
                  </button>
                ))}
                {stats.recentIssues.length === 0 && (
                  <p className="text-xs" style={{ color: 'var(--text-muted)' }}>
                    {t('admin.dash.noIssues')}
                  </p>
                )}
              </div>
            </div>
          </div>
        </>
      ) : null}
    </div>
  );
};
