import React, { useState, useEffect, useMemo } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Search,
  ChevronRight,
  History as HistoryIcon,
} from 'lucide-react';
import { Card } from '../components/ui/Card';
import { Input } from '../components/ui/Input';
import { EmptyState } from '../components/ui/EmptyState';
import { api } from '../services/api';
import { DocumentItem } from '../types';

export const History: React.FC = () => {
  const [historyItems, setHistoryItems] = useState<DocumentItem[]>([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState<'ALL' | 'VERIFIED_ONLY' | 'HAS_ANOMALIES'>('ALL');
  const navigate = useNavigate();

  useEffect(() => {
    api.getHistory().then(setHistoryItems);
  }, []);

  const filteredItems = useMemo(() => {
    return historyItems.filter((item) => {
      if (statusFilter === 'VERIFIED_ONLY' && (item.suspicious > 0 || item.hallucinated > 0)) {
        return false;
      }
      if (statusFilter === 'HAS_ANOMALIES' && item.suspicious === 0 && item.hallucinated === 0) {
        return false;
      }
      if (!searchQuery.trim()) return true;
      return item.filename.toLowerCase().includes(searchQuery.toLowerCase());
    });
  }, [historyItems, statusFilter, searchQuery]);

  return (
    <div className="space-y-6">
      {/* Title */}
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-slate-900">
          Analysis History
        </h1>
        <p className="mt-1 text-xs text-slate-500">
          Audit trail and historical logs of all analyzed student essays.
        </p>
      </div>

      {/* Filters & Search */}
      <div className="flex flex-col sm:flex-row gap-3 items-stretch sm:items-center justify-between">
        <div className="inline-flex rounded-lg bg-slate-100 p-0.5 self-start">
          <button
            onClick={() => setStatusFilter('ALL')}
            className={`px-3 py-1.5 text-xs font-medium rounded-md transition-colors ${
              statusFilter === 'ALL'
                ? 'bg-white text-slate-800 shadow-xs'
                : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            All Analyses ({historyItems.length})
          </button>
          <button
            onClick={() => setStatusFilter('HAS_ANOMALIES')}
            className={`px-3 py-1.5 text-xs font-medium rounded-md transition-colors ${
              statusFilter === 'HAS_ANOMALIES'
                ? 'bg-white text-amber-800 shadow-xs'
                : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            With Anomalies ({historyItems.filter((i) => i.suspicious > 0 || i.hallucinated > 0).length})
          </button>
          <button
            onClick={() => setStatusFilter('VERIFIED_ONLY')}
            className={`px-3 py-1.5 text-xs font-medium rounded-md transition-colors ${
              statusFilter === 'VERIFIED_ONLY'
                ? 'bg-white text-emerald-800 shadow-xs'
                : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            100% Clean ({historyItems.filter((i) => i.suspicious === 0 && i.hallucinated === 0).length})
          </button>
        </div>

        <div className="w-full sm:w-72">
          <Input
            type="text"
            placeholder="Search history by document name..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            leftIcon={<Search className="w-3.5 h-3.5" />}
            className="py-1.5 text-xs"
          />
        </div>
      </div>

      {/* History Table */}
      {filteredItems.length === 0 ? (
        <EmptyState
          icon={<HistoryIcon className="w-7 h-7" />}
          title="No history records found"
          description="Try modifying your keyword search or adjusting your status filters."
          actionLabel="Reset filters"
          onAction={() => {
            setStatusFilter('ALL');
            setSearchQuery('');
          }}
        />
      ) : (
        <Card className="overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs border-collapse">
              <thead>
                <tr className="border-b border-slate-100 bg-slate-50/80 text-slate-500 uppercase tracking-wider font-semibold">
                  <th className="py-2.5 px-4">Document</th>
                  <th className="py-2.5 px-4">Date Checked</th>
                  <th className="py-2.5 px-4 text-center">Citations</th>
                  <th className="py-2.5 px-3 text-center text-emerald-700">Verified</th>
                  <th className="py-2.5 px-3 text-center text-amber-700">Suspicious</th>
                  <th className="py-2.5 px-3 text-center text-rose-700">Hallucinated</th>
                  <th className="py-2.5 px-4">Integrity Score</th>
                  <th className="py-2.5 px-4 text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {filteredItems.map((item) => (
                  <tr
                    key={item.id}
                    onClick={() => navigate(`/reports/${item.id}`)}
                    className="hover:bg-slate-50/80 cursor-pointer transition-colors"
                  >
                    <td className="py-3 px-4 font-semibold text-slate-800">
                      <div className="line-clamp-1">{item.filename}</div>
                      <span className="text-2xs font-normal text-slate-400">
                        {item.fileSize}
                      </span>
                    </td>

                    <td className="py-3 px-4 text-slate-500 whitespace-nowrap">
                      {item.uploadDate}
                    </td>

                    <td className="py-3 px-4 text-center font-mono font-medium text-slate-700">
                      {item.totalCitations}
                    </td>

                    <td className="py-3 px-3 text-center font-semibold text-emerald-700">
                      {item.verified}
                    </td>

                    <td className="py-3 px-3 text-center font-semibold text-amber-700">
                      {item.suspicious}
                    </td>

                    <td className="py-3 px-3 text-center font-semibold text-rose-700">
                      {item.hallucinated}
                    </td>

                    <td className="py-3 px-4">
                      <span
                        className={`font-bold ${
                          item.integrityScore >= 80
                            ? 'text-emerald-700'
                            : item.integrityScore >= 65
                            ? 'text-amber-700'
                            : 'text-rose-700'
                        }`}
                      >
                        {item.integrityScore}%
                      </span>
                    </td>

                    <td className="py-3 px-4 text-right">
                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          navigate(`/reports/${item.id}`);
                        }}
                        className="inline-flex items-center gap-1 text-xs font-semibold text-blue-600 hover:text-blue-800"
                      >
                        <span>View report</span>
                        <ChevronRight className="w-3.5 h-3.5" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>
      )}
    </div>
  );
};
