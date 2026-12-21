import React, { useState } from 'react';
import {
  TrendingDown,
  Download,
  Building,
  Award,
  Percent,
} from 'lucide-react';
import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  BarChart,
  Bar,
  Legend,
} from 'recharts';
import { adminApi } from '../../services/adminApi';
import { useLiveData } from '../../hooks/useLiveData';
import { RefreshControl } from '../../components/ui/RefreshControl';
import { useLanguage } from '../../contexts/LanguageContext';

export const AdminAnalytics: React.FC = () => {
  const { t } = useLanguage();
  const [timeRange, setTimeRange] = useState<'30d' | '90d' | '1y'>('30d');
  const { data, error, loading, refreshing, lastUpdated, refresh } = useLiveData(
    (signal) => adminApi.getAnalytics(timeRange, signal),
    [timeRange],
    { intervalMs: 30000, topics: ['documents'] },
  );

  const handleExportData = () => {
    if (!data) return;
    const jsonStr = JSON.stringify(data, null, 2);
    const blob = new Blob([jsonStr], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `vericite_analytics_${timeRange}_${new Date().toISOString().slice(0, 10)}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  if (!data) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[50vh] gap-3">
        {error && !loading ? (
          <>
            <p className="text-xs" style={{ color: 'var(--status-hallucinated)' }}>⚠️ {error}</p>
            <button onClick={refresh} className="px-3 py-1.5 rounded-lg text-xs border" style={{ borderColor: 'var(--border-default)', color: 'var(--text-primary)' }}>
              {t('common.retry')}
            </button>
          </>
        ) : (
          <>
            <div
              className="w-8 h-8 rounded-full border-2 border-t-transparent animate-spin"
              style={{ borderColor: 'var(--admin-accent-border)', borderTopColor: 'var(--admin-accent)' }}
            />
            <p className="text-xs" style={{ color: 'var(--text-muted)' }}>
              {t('admin.analytics.loading')}
            </p>
          </>
        )}
      </div>
    );
  }

  const maxRate = Math.max(0, ...data.hallucinationTrend.map((p) => p.rate));
  const yMax = Math.max(5, Math.ceil((maxRate * 1.2) / 5) * 5);
  const delta = data.trendDelta;
  const prevLabel =
    timeRange === '30d'
      ? t('admin.analytics.prev30d')
      : timeRange === '90d'
        ? t('admin.analytics.prev90d')
        : t('admin.analytics.prev1y');

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-xl font-semibold tracking-tight" style={{ color: 'var(--text-primary)' }}>
            {t('admin.analytics.title')}
          </h1>
          <p className="text-xs mt-0.5" style={{ color: 'var(--text-muted)' }}>
            {t('admin.analytics.subtitle')}
          </p>
        </div>

        <div className="flex items-center gap-3 flex-wrap">
          <RefreshControl
            refreshing={refreshing}
            lastUpdated={lastUpdated}
            onRefresh={refresh}
            error={error}
            intervalSec={30}
          />
          {/* Time range picker */}
          <div
            className="flex items-center p-1 rounded-lg border text-xs"
            style={{ background: 'var(--bg-card)', borderColor: 'var(--border-default)' }}
          >
            {(['30d', '90d', '1y'] as const).map((r) => (
              <button
                key={r}
                onClick={() => setTimeRange(r)}
                className="px-2.5 py-1 rounded-md font-medium transition-all"
                style={{
                  background: timeRange === r ? 'var(--bg-elevated)' : 'transparent',
                  color: timeRange === r ? 'var(--text-primary)' : 'var(--text-muted)',
                }}
              >
                {r === '30d'
                  ? t('admin.analytics.range30d')
                  : r === '90d'
                    ? t('admin.analytics.range90d')
                    : t('admin.analytics.range1y')}
              </button>
            ))}
          </div>

          <button
            onClick={handleExportData}
            className="px-3 py-1.5 rounded-lg text-xs font-medium flex items-center gap-1.5 border transition-all hover:opacity-90"
            style={{
              background: 'var(--bg-card)',
              borderColor: 'var(--border-default)',
              color: 'var(--text-primary)',
            }}
          >
            <Download className="w-3.5 h-3.5" />
            <span>{t('admin.analytics.exportMetrics')}</span>
          </button>
        </div>
      </div>

      {/* Row 1: Charts (Hallucination Rate Trend + Distribution Histogram) */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Chart 1: Hallucination Rate Trend */}
        <div
          className="rounded-xl p-5 border space-y-4"
          style={{ background: 'var(--bg-card)', borderColor: 'var(--border-default)' }}
        >
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-sm font-semibold flex items-center gap-2" style={{ color: 'var(--text-primary)' }}>
                <TrendingDown className="w-4 h-4 text-emerald-400" /> {t('admin.analytics.hallTrendTitle')}
              </h2>
              <p className="text-2xs mt-0.5" style={{ color: 'var(--text-muted)' }}>
                {timeRange === '1y'
                  ? t('admin.analytics.hallTrendSubMonthly')
                  : t('admin.analytics.hallTrendSubDaily')}
              </p>
            </div>
            {delta != null ? (
              <span
                className="font-mono text-xs font-bold px-2 py-0.5 rounded border"
                style={{
                  color: delta <= 0 ? 'var(--status-verified)' : 'var(--status-hallucinated)',
                  background: delta <= 0 ? 'var(--status-verified-bg)' : 'var(--status-hallucinated-bg)',
                  borderColor: delta <= 0 ? 'var(--status-verified-border)' : 'var(--status-hallucinated-border)',
                }}
              >
                {delta > 0 ? '+' : ''}{delta} {t('admin.analytics.vsPrev', { prev: prevLabel })}
              </span>
            ) : (
              <span className="font-mono text-2xs" style={{ color: 'var(--text-xmuted)' }}>
                {t('admin.analytics.noPrior')}
              </span>
            )}
          </div>

          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={data.hallucinationTrend}>
                <CartesianGrid strokeDasharray="3 3" stroke="var(--border-subtle)" />
                <XAxis dataKey="date" stroke="var(--text-muted)" fontSize={11} tickLine={false} />
                <YAxis
                  stroke="var(--text-muted)"
                  fontSize={11}
                  tickLine={false}
                  domain={[0, yMax]}
                  tickFormatter={(v: number) => `${v}%`}
                />
                <Tooltip
                  contentStyle={{
                    background: 'var(--bg-surface)',
                    border: '1px solid var(--border-strong)',
                    borderRadius: 8,
                    fontSize: 12,
                    color: 'var(--text-primary)',
                  }}
                  formatter={(val: any) => [`${val}%`, t('admin.analytics.hallRateLabel')]}
                />
                <Line
                  type="monotone"
                  dataKey="rate"
                  stroke="#f87171"
                  strokeWidth={2.5}
                  dot={data.hallucinationTrend.length > 31 ? false : { r: 3, fill: '#f87171' }}
                  activeDot={{ r: 6 }}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Chart 2: Integrity Score Distribution */}
        <div
          className="rounded-xl p-5 border space-y-4"
          style={{ background: 'var(--bg-card)', borderColor: 'var(--border-default)' }}
        >
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-sm font-semibold flex items-center gap-2" style={{ color: 'var(--text-primary)' }}>
                <Percent className="w-4 h-4 text-amber-400" /> {t('admin.analytics.integrityDistTitle')}
              </h2>
              <p className="text-2xs mt-0.5" style={{ color: 'var(--text-muted)' }}>
                {t('admin.analytics.integrityDistSub')}
              </p>
            </div>
          </div>

          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.integrityDistribution}>
                <CartesianGrid strokeDasharray="3 3" stroke="var(--border-subtle)" />
                <XAxis dataKey="range" stroke="var(--text-muted)" fontSize={11} tickLine={false} />
                <YAxis stroke="var(--text-muted)" fontSize={11} tickLine={false} allowDecimals={false} />
                <Tooltip
                  contentStyle={{
                    background: 'var(--bg-surface)',
                    border: '1px solid var(--border-strong)',
                    borderRadius: 8,
                    fontSize: 12,
                    color: 'var(--text-primary)',
                  }}
                  formatter={(val: any) => [val, t('admin.analytics.col.docs')]}
                />
                <Bar dataKey="count" fill="var(--admin-accent)" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Row 2: Department Breakdown Stacked Bar Chart */}
      <div
        className="rounded-xl p-5 border space-y-4"
        style={{ background: 'var(--bg-card)', borderColor: 'var(--border-default)' }}
      >
        <div>
          <h2 className="text-sm font-semibold flex items-center gap-2" style={{ color: 'var(--text-primary)' }}>
            <Building className="w-4 h-4 text-amber-400" /> {t('admin.analytics.byDeptTitle')}
          </h2>
          <p className="text-2xs mt-0.5" style={{ color: 'var(--text-muted)' }}>
            {t('admin.analytics.byDeptSub')}
          </p>
        </div>

        <div className="h-72">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={data.byDepartment}>
              <CartesianGrid strokeDasharray="3 3" stroke="var(--border-subtle)" />
              <XAxis dataKey="department" stroke="var(--text-muted)" fontSize={11} tickLine={false} />
              <YAxis stroke="var(--text-muted)" fontSize={11} tickLine={false} />
              <Tooltip
                contentStyle={{
                  background: 'var(--bg-surface)',
                  border: '1px solid var(--border-strong)',
                  borderRadius: 8,
                  fontSize: 12,
                  color: 'var(--text-primary)',
                }}
              />
              <Legend wrapperStyle={{ fontSize: 11, paddingTop: 10 }} />
              <Bar dataKey="verified" name={t('status.VERIFIED')} fill="var(--status-verified)" stackId="a" radius={[0, 0, 0, 0]} />
              <Bar dataKey="suspicious" name={t('status.SUSPICIOUS')} fill="var(--status-suspicious)" stackId="a" />
              <Bar dataKey="hallucinated" name={t('status.HALLUCINATED')} fill="var(--status-hallucinated)" stackId="a" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Row 3: Top Users Leaderboard */}
      <div
        className="rounded-xl overflow-hidden border"
        style={{ background: 'var(--bg-card)', borderColor: 'var(--border-default)' }}
      >
        <div className="p-4 border-b flex items-center justify-between" style={{ borderColor: 'var(--border-subtle)' }}>
          <div className="flex items-center gap-2">
            <Award className="w-4 h-4 text-amber-400" />
            <h2 className="text-sm font-semibold" style={{ color: 'var(--text-primary)' }}>
              {t('admin.analytics.topUsersTitle')}
            </h2>
          </div>
          <span className="text-xs" style={{ color: 'var(--text-muted)' }}>
            {t('admin.analytics.topUsersSub')}
          </span>
        </div>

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
                <th className="py-2.5 px-4 w-12 text-center">{t('admin.analytics.col.rank')}</th>
                <th className="py-2.5 px-3">{t('admin.analytics.col.researcher')}</th>
                <th className="py-2.5 px-3">{t('admin.analytics.col.dept')}</th>
                <th className="py-2.5 px-3 text-center">{t('admin.analytics.col.docs')}</th>
                <th className="py-2.5 px-3 text-right">{t('admin.analytics.col.avgScore')}</th>
              </tr>
            </thead>
            <tbody className="divide-y" style={{ borderColor: 'var(--border-subtle)' }}>
              {data.topUsers.map((user) => (
                <tr
                  key={user.rank}
                  className="hover-row transition-colors"
                  style={{ color: 'var(--text-secondary)' }}
                >
                  <td className="py-3 px-4 text-center">
                    <span
                      className="inline-flex items-center justify-center w-6 h-6 rounded-full font-mono text-2xs font-bold"
                      style={
                        user.rank === 1
                          ? { background: 'var(--admin-accent-bg)', color: 'var(--admin-accent-text)', border: '1px solid var(--admin-accent-border)' }
                          : user.rank === 2
                            ? { background: 'var(--bg-elevated)', color: 'var(--text-primary)', border: '1px solid var(--border-strong)' }
                            : user.rank === 3
                              ? { background: 'rgba(180,83,9,0.14)', color: 'var(--status-mismatch)', border: '1px solid rgba(180,83,9,0.32)' }
                              : { color: 'var(--text-muted)' }
                      }
                    >
                      {user.rank}
                    </span>
                  </td>

                  <td className="py-3 px-3">
                    <span className="font-semibold text-xs block" style={{ color: 'var(--text-primary)' }}>{user.name}</span>
                    <span className="text-3xs font-mono" style={{ color: 'var(--text-muted)' }}>{user.email}</span>
                  </td>

                  <td className="py-3 px-3">
                    <span style={{ color: 'var(--text-secondary)' }}>{user.department}</span>
                  </td>

                  <td className="py-3 px-3 text-center font-mono font-semibold" style={{ color: 'var(--text-primary)' }}>
                    {user.documentCount}
                  </td>

                  <td className="py-3 px-3 text-right">
                    <span
                      className="font-mono font-bold px-2 py-0.5 rounded text-2xs"
                      style={{
                        color:
                          user.avgIntegrity >= 80
                            ? 'var(--status-verified)'
                            : user.avgIntegrity >= 65
                              ? 'var(--status-suspicious)'
                              : 'var(--status-hallucinated)',
                        background: 'var(--bg-elevated)',
                        border: '1px solid var(--border-default)',
                      }}
                    >
                      {user.avgIntegrity}%
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default AdminAnalytics;
