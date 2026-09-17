import React, { useState, useEffect, useMemo } from 'react';
import { useNavigate } from 'react-router-dom';
import { Search, ChevronRight, History as HistoryIcon, FileText } from 'lucide-react';
import { Input } from '../components/ui/Input';
import { EmptyState } from '../components/ui/EmptyState';
import { api } from '../services/api';
import { DocumentItem } from '../types';

const getIntegrityColor = (score: number) =>
  score >= 80 ? '#34d399' : score >= 65 ? '#fbbf24' : '#fb7185';

export const History: React.FC = () => {
  const [historyItems, setHistoryItems] = useState<DocumentItem[]>([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState<'ALL' | 'VERIFIED_ONLY' | 'HAS_ANOMALIES'>('ALL');
  const navigate = useNavigate();

  useEffect(() => { api.getHistory().then(setHistoryItems); }, []);

  const filteredItems = useMemo(() => historyItems.filter((item) => {
    if (statusFilter === 'VERIFIED_ONLY' && (item.suspicious > 0 || item.hallucinated > 0)) return false;
    if (statusFilter === 'HAS_ANOMALIES' && item.suspicious === 0 && item.hallucinated === 0) return false;
    if (!searchQuery.trim()) return true;
    return item.filename.toLowerCase().includes(searchQuery.toLowerCase());
  }), [historyItems, statusFilter, searchQuery]);

  const filterTabs = [
    { key: 'ALL', label: `All Analyses`, count: historyItems.length, color: 'text-slate-300' },
    { key: 'HAS_ANOMALIES', label: 'With Anomalies', count: historyItems.filter((i) => i.suspicious > 0 || i.hallucinated > 0).length, color: 'text-amber-400' },
    { key: 'VERIFIED_ONLY', label: '100% Clean', count: historyItems.filter((i) => i.suspicious === 0 && i.hallucinated === 0).length, color: 'text-emerald-400' },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-3xl font-bold text-white tracking-tight">Analysis History</h1>
        <p className="mt-1 text-sm text-slate-500">Audit trail and logs of all analyzed student essays.</p>
      </div>

      <div className="flex flex-col sm:flex-row gap-3 items-stretch sm:items-center justify-between">
        <div className="flex gap-1 p-1 rounded-xl"
          style={{ background: 'rgba(255,255,255,0.04)', border: '1px solid rgba(255,255,255,0.07)' }}>
          {filterTabs.map((tab) => (
            <button key={tab.key}
              onClick={() => setStatusFilter(tab.key as any)}
              className={`px-3 py-1.5 text-xs font-semibold rounded-lg transition-all whitespace-nowrap ${
                statusFilter === tab.key ? `${tab.color} bg-white/8` : 'text-slate-500 hover:text-slate-300'
              }`}>
              {tab.label} ({tab.count})
            </button>
          ))}
        </div>
        <div className="w-full sm:w-64">
          <Input type="text" placeholder="Search history..." value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)} leftIcon={<Search className="w-3.5 h-3.5" />} />
        </div>
      </div>

      {filteredItems.length === 0 ? (
        <EmptyState icon={<HistoryIcon className="w-7 h-7" />} title="No history records found"
          description="Try modifying your keyword search or adjusting your status filters."
          actionLabel="Reset filters" onAction={() => { setStatusFilter('ALL'); setSearchQuery(''); }} />
      ) : (
        <div className="glass rounded-2xl overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-xs border-collapse">
              <thead>
                <tr style={{ borderBottom: '1px solid rgba(255,255,255,0.06)' }}>
                  {['Document', 'Date Checked', 'Citations', 'Verified', 'Suspicious', 'Hallucinated', 'Score', ''].map((h, i) => (
                    <th key={i} className={`py-3 px-4 text-2xs font-semibold uppercase tracking-wider text-slate-500 ${i > 2 && i < 7 ? 'text-center' : i === 7 ? 'text-right' : ''}`}>
                      {h}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {filteredItems.map((item) => (
                  <tr key={item.id} onClick={() => navigate(`/reports/${item.id}`)}
                    className="table-row-dark cursor-pointer group">
                    <td className="py-3.5 px-4">
                      <div className="flex items-center gap-2.5">
                        <div className="p-1.5 rounded-lg flex-shrink-0"
                          style={{ background: 'rgba(59,130,246,0.08)', border: '1px solid rgba(59,130,246,0.15)' }}>
                          <FileText className="w-3.5 h-3.5 text-blue-400" />
                        </div>
                        <div className="min-w-0">
                          <div className="font-semibold text-slate-200 group-hover:text-blue-400 transition-colors truncate max-w-[180px]">
                            {item.filename}
                          </div>
                          <span className="text-2xs text-slate-600">{item.fileSize}</span>
                        </div>
                      </div>
                    </td>
                    <td className="py-3.5 px-4 text-slate-500 whitespace-nowrap">{item.uploadDate}</td>
                    <td className="py-3.5 px-4 text-center font-mono font-semibold text-slate-300">{item.totalCitations}</td>
                    <td className="py-3.5 px-4 text-center font-bold text-emerald-400">{item.verified}</td>
                    <td className="py-3.5 px-4 text-center font-bold text-amber-400">{item.suspicious}</td>
                    <td className="py-3.5 px-4 text-center font-bold text-rose-400">{item.hallucinated}</td>
                    <td className="py-3.5 px-4">
                      <span className="font-bold font-mono text-sm" style={{ color: getIntegrityColor(item.integrityScore) }}>
                        {item.integrityScore}%
                      </span>
                    </td>
                    <td className="py-3.5 px-4 text-right">
                      <button onClick={(e) => { e.stopPropagation(); navigate(`/reports/${item.id}`); }}
                        className="inline-flex items-center gap-0.5 text-xs font-semibold text-slate-600 hover:text-blue-400 transition-colors group-hover:text-blue-400">
                        <span>Report</span>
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
