import React, { useState, useEffect, useMemo } from 'react';
import { useNavigate } from 'react-router-dom';
import { Search, ChevronRight, Clock, FileText } from 'lucide-react';
import { Input } from '../components/ui/Input';
import { EmptyState } from '../components/ui/EmptyState';
import { api } from '../services/api';
import { DocumentItem } from '../types';
import { useLanguage } from '../contexts/LanguageContext';

const getIntegrityColor = (score: number) =>
  score >= 80 ? 'var(--status-verified)' : score >= 65 ? 'var(--status-suspicious)' : 'var(--status-hallucinated)';

export const History: React.FC = () => {
  const [historyItems, setHistoryItems] = useState<DocumentItem[]>([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState<'ALL' | 'VERIFIED_ONLY' | 'HAS_ANOMALIES'>('ALL');
  const navigate = useNavigate();
  const { t } = useLanguage();

  useEffect(() => { api.getHistory().then(setHistoryItems).catch(() => {}); }, []);

  const filteredItems = useMemo(() => historyItems.filter((item) => {
    if (statusFilter === 'VERIFIED_ONLY' && (item.suspicious > 0 || item.hallucinated > 0)) return false;
    if (statusFilter === 'HAS_ANOMALIES' && item.suspicious === 0 && item.hallucinated === 0) return false;
    if (!searchQuery.trim()) return true;
    return item.filename.toLowerCase().includes(searchQuery.toLowerCase());
  }), [historyItems, statusFilter, searchQuery]);

  const filterTabs = [
    { key: 'ALL', label: t('history.tab.all'), count: historyItems.length },
    { key: 'HAS_ANOMALIES', label: t('history.tab.anomalies'), count: historyItems.filter((i) => i.suspicious > 0 || i.hallucinated > 0).length },
    { key: 'VERIFIED_ONLY', label: t('history.tab.clean'), count: historyItems.filter((i) => i.suspicious === 0 && i.hallucinated === 0).length },
  ];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="page-header flex flex-col sm:flex-row sm:items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight" style={{ color: 'var(--text-primary)' }}>
            {t('history.title')}
          </h1>
          <p className="mt-1 text-sm" style={{ color: 'var(--text-muted)' }}>
            {t('history.subtitle')}
          </p>
        </div>
      </div>

      {/* Controls */}
      <div className="flex flex-col sm:flex-row gap-3 items-stretch sm:items-center justify-between">
        <div className="flex gap-0" style={{ borderBottom: '1px solid var(--border-subtle)' }}>
          {filterTabs.map((tab) => (
            <button
              key={tab.key}
              onClick={() => setStatusFilter(tab.key as 'ALL' | 'VERIFIED_ONLY' | 'HAS_ANOMALIES')}
              className="px-4 py-2 text-xs font-medium transition-all relative whitespace-nowrap"
              style={{
                color: statusFilter === tab.key ? 'var(--text-primary)' : 'var(--text-muted)',
                borderBottom: statusFilter === tab.key ? '1px solid var(--text-primary)' : '1px solid transparent',
                marginBottom: '-1px',
              }}
            >
              {tab.label}
              <span
                className="ml-1.5 text-2xs font-mono"
                style={{ color: statusFilter === tab.key ? 'var(--text-secondary)' : 'var(--text-xmuted)' }}
              >
                {tab.count}
              </span>
            </button>
          ))}
        </div>
        <div className="w-full sm:w-56">
          <Input
            id="history-search"
            type="text"
            placeholder={t('history.searchPlaceholder')}
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            leftIcon={<Search className="w-3.5 h-3.5" />}
          />
        </div>
      </div>

      {/* List */}
      {filteredItems.length === 0 ? (
        <EmptyState
          icon={<Clock className="w-7 h-7" />}
          title={t('history.emptyTitle')}
          description={t('history.emptyDesc')}
          actionLabel={t('common.resetFilters')}
          onAction={() => { setStatusFilter('ALL'); setSearchQuery(''); }}
        />
      ) : (
        <div className="rounded-xl overflow-hidden" style={{ border: '1px solid var(--border-subtle)' }}>
          <div className="overflow-x-auto">
            <table className="w-full text-xs border-collapse">
              <thead>
                <tr style={{ borderBottom: '1px solid var(--border-subtle)', background: 'rgba(255,255,255,0.015)' }}>
                  {[
                    t('dash.col.document'),
                    t('dash.col.date'),
                    t('dash.col.citations'),
                    t('status.VERIFIED'),
                    t('status.SUSPICIOUS'),
                    t('status.HALLUCINATED'),
                    t('history.col.score'),
                    '',
                  ].map((h, i) => (
                    <th
                      key={i}
                      className={`py-2.5 px-4 font-medium text-2xs uppercase tracking-wider ${
                        i > 2 && i < 7 ? 'text-center' : i === 7 ? 'text-right' : 'text-left'
                      }`}
                      style={{ color: 'var(--text-xmuted)' }}
                    >
                      {h}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {filteredItems.map((item) => (
                  <tr
                    key={item.id}
                    onClick={() => navigate(`/reports/${item.id}`)}
                    className="table-row cursor-pointer group"
                  >
                    <td className="py-3 px-4">
                      <div className="flex items-center gap-2.5">
                        <div
                          className="p-1.5 rounded-lg flex-shrink-0"
                          style={{ background: 'rgba(255,255,255,0.04)', border: '1px solid var(--border-subtle)' }}
                        >
                          <FileText className="w-3 h-3" style={{ color: 'var(--text-muted)' }} />
                        </div>
                        <div className="min-w-0">
                          <div
                            className="font-medium transition-colors group-hover:text-white truncate max-w-[180px]"
                            style={{ color: 'var(--text-secondary)' }}
                          >
                            {item.filename}
                          </div>
                          <span className="text-2xs" style={{ color: 'var(--text-xmuted)' }}>{item.fileSize}</span>
                        </div>
                      </div>
                    </td>
                    <td className="py-3 px-4 whitespace-nowrap" style={{ color: 'var(--text-muted)' }}>{item.uploadDate}</td>
                    <td className="py-3 px-4 text-center font-mono" style={{ color: 'var(--text-secondary)' }}>{item.totalCitations}</td>
                    <td className="py-3 px-4 text-center font-mono font-semibold" style={{ color: 'var(--status-verified)' }}>{item.verified}</td>
                    <td className="py-3 px-4 text-center font-mono font-semibold" style={{ color: 'var(--status-suspicious)' }}>{item.suspicious}</td>
                    <td className="py-3 px-4 text-center font-mono font-semibold" style={{ color: 'var(--status-hallucinated)' }}>{item.hallucinated}</td>
                    <td className="py-3 px-4">
                      <span className="font-mono font-semibold text-xs" style={{ color: getIntegrityColor(item.integrityScore) }}>
                        {item.integrityScore}%
                      </span>
                    </td>
                    <td className="py-3 px-4 text-right">
                      <button
                        onClick={(e) => { e.stopPropagation(); navigate(`/reports/${item.id}`); }}
                        className="inline-flex items-center gap-0.5 text-2xs font-medium transition-colors group-hover:text-white"
                        style={{ color: 'var(--text-muted)' }}
                      >
                        {t('common.report')}
                        <ChevronRight className="w-3.5 h-3.5" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
};
