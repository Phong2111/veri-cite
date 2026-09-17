import React, { useState, useMemo } from 'react';
import { Search, ChevronRight, SlidersHorizontal } from 'lucide-react';
import { Citation, CitationStatus } from '../../types';
import { CitationBadge } from './CitationBadge';
import { Input } from '../ui/Input';
import { EmptyState } from '../ui/EmptyState';

interface CitationTableProps {
  citations: Citation[];
  onSelectCitation: (citation: Citation) => void;
  selectedCitationId?: string;
}

export const CitationTable: React.FC<CitationTableProps> = ({
  citations,
  onSelectCitation,
  selectedCitationId,
}) => {
  const [searchQuery, setSearchQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState<'ALL' | CitationStatus>('ALL');
  const [sortBy, setSortBy] = useState<'index' | 'similarity' | 'status'>('index');

  const filteredCitations = useMemo(() => {
    return citations
      .filter((c) => {
        if (statusFilter !== 'ALL' && c.status !== statusFilter) return false;
        if (!searchQuery.trim()) return true;
        const q = searchQuery.toLowerCase();
        return (
          c.marker.toLowerCase().includes(q) ||
          c.title.toLowerCase().includes(q) ||
          c.authors.some((a) => a.toLowerCase().includes(q)) ||
          (c.doi && c.doi.toLowerCase().includes(q)) ||
          c.citationText.toLowerCase().includes(q)
        );
      })
      .sort((a, b) => {
        if (sortBy === 'similarity') return (b.semanticSimilarity ?? -1) - (a.semanticSimilarity ?? -1);
        if (sortBy === 'status') {
          const p: Record<CitationStatus, number> = { HALLUCINATED: 3, SUSPICIOUS: 2, METADATA_MISMATCH: 1, UNVERIFIABLE: 0, VERIFIED: -1 };
          return p[b.status] - p[a.status];
        }
        return 0;
      });
  }, [citations, statusFilter, searchQuery, sortBy]);

  const counts = useMemo(() => ({
    all: citations.length,
    verified: citations.filter((c) => c.status === 'VERIFIED').length,
    suspicious: citations.filter((c) => c.status === 'SUSPICIOUS').length,
    hallucinated: citations.filter((c) => c.status === 'HALLUCINATED').length,
  }), [citations]);

  const filterTabs = [
    { key: 'ALL', label: `All (${counts.all})`, color: 'text-slate-300' },
    { key: 'VERIFIED', label: `Verified (${counts.verified})`, color: 'text-emerald-400' },
    { key: 'SUSPICIOUS', label: `Suspicious (${counts.suspicious})`, color: 'text-amber-400' },
    { key: 'HALLUCINATED', label: `Hallucinated (${counts.hallucinated})`, color: 'text-rose-400' },
  ];

  const getSimColor = (pct: number) =>
    pct >= 70 ? '#34d399' : pct >= 45 ? '#fbbf24' : '#fb7185';

  return (
    <div className="space-y-4">
      {/* Controls */}
      <div className="flex flex-col sm:flex-row gap-3 items-stretch sm:items-center justify-between">
        {/* Filter tabs */}
        <div className="flex gap-1 p-1 rounded-xl overflow-x-auto"
          style={{ background: 'rgba(255,255,255,0.04)', border: '1px solid rgba(255,255,255,0.07)' }}>
          {filterTabs.map((tab) => (
            <button
              key={tab.key}
              onClick={() => setStatusFilter(tab.key as any)}
              className={`px-3 py-1.5 text-xs font-semibold rounded-lg transition-all whitespace-nowrap ${
                statusFilter === tab.key
                  ? `${tab.color} bg-white/8`
                  : 'text-slate-500 hover:text-slate-300'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>

        <div className="flex items-center gap-2">
          <div className="w-56">
            <Input
              type="text"
              placeholder="Search citations..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              leftIcon={<Search className="w-3.5 h-3.5" />}
            />
          </div>
          <div className="flex items-center gap-1.5 px-3 py-2 rounded-xl text-xs font-medium text-slate-400 flex-shrink-0"
            style={{ background: 'rgba(255,255,255,0.04)', border: '1px solid rgba(255,255,255,0.07)' }}>
            <SlidersHorizontal className="w-3.5 h-3.5" />
            <select
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value as any)}
              className="bg-transparent text-xs font-medium text-slate-400 focus:outline-none cursor-pointer"
              style={{ colorScheme: 'dark' }}
            >
              <option value="index">Default order</option>
              <option value="similarity">Similarity score</option>
              <option value="status">Risk severity</option>
            </select>
          </div>
        </div>
      </div>

      {/* Table */}
      {filteredCitations.length === 0 ? (
        <EmptyState
          icon={<Search className="w-6 h-6" />}
          title="No citations match your filter"
          description="Try adjusting your search or switching filter tabs."
          actionLabel="Reset filters"
          onAction={() => { setStatusFilter('ALL'); setSearchQuery(''); }}
        />
      ) : (
        <div className="glass rounded-2xl overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-xs border-collapse">
              <thead>
                <tr style={{ borderBottom: '1px solid rgba(255,255,255,0.06)' }}>
                  {['#', 'Citation Marker', 'Referenced Source', 'Semantic Match', 'Status', ''].map((h, i) => (
                    <th key={i}
                      className={`py-3 px-4 text-2xs font-semibold uppercase tracking-wider text-slate-500 ${i === 0 ? 'text-center w-10' : i === 3 ? 'w-36' : i === 4 ? 'w-32' : i === 5 ? 'text-right w-16' : ''}`}>
                      {h}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {filteredCitations.map((citation, index) => {
                  const isSelected = citation.id === selectedCitationId;
                  const simPercent = citation.semanticSimilarity !== undefined
                    ? Math.round(citation.semanticSimilarity * 100) : null;

                  return (
                    <tr
                      key={citation.id}
                      onClick={() => onSelectCitation(citation)}
                      className={`cursor-pointer group transition-all ${isSelected ? 'table-row-selected' : 'table-row-dark'}`}
                    >
                      <td className="py-3.5 px-4 text-center text-slate-600 font-mono">#{index + 1}</td>

                      <td className="py-3.5 px-4">
                        <div className="font-semibold text-slate-200 group-hover:text-blue-400 transition-colors">
                          {citation.marker}
                        </div>
                        <div className="text-slate-500 text-2xs mt-0.5 line-clamp-1">
                          {citation.authors.join(', ')}{citation.year ? ` (${citation.year})` : ''}
                        </div>
                      </td>

                      <td className="py-3.5 px-4 max-w-[260px]">
                        <div className="font-medium text-slate-300 line-clamp-1 group-hover:text-blue-400 transition-colors">
                          {citation.title}
                        </div>
                        {citation.venue && (
                          <div className="text-slate-600 text-2xs italic mt-0.5 line-clamp-1">{citation.venue}</div>
                        )}
                      </td>

                      <td className="py-3.5 px-4">
                        {simPercent !== null ? (
                          <div className="space-y-1.5">
                            <span className="font-bold text-xs" style={{ color: getSimColor(simPercent) }}>
                              {simPercent}%
                            </span>
                            <div className="w-20 h-1 rounded-full overflow-hidden" style={{ background: 'rgba(255,255,255,0.06)' }}>
                              <div className="h-full rounded-full"
                                style={{ width: `${simPercent}%`, background: getSimColor(simPercent) }} />
                            </div>
                          </div>
                        ) : (
                          <span className="text-slate-700 font-mono">—</span>
                        )}
                      </td>

                      <td className="py-3.5 px-4">
                        <CitationBadge status={citation.status} size="sm" />
                      </td>

                      <td className="py-3.5 px-4 text-right">
                        <button
                          onClick={(e) => { e.stopPropagation(); onSelectCitation(citation); }}
                          className="inline-flex items-center gap-0.5 text-xs font-semibold text-slate-600 hover:text-blue-400 transition-colors group-hover:text-blue-400"
                        >
                          <span>View</span>
                          <ChevronRight className="w-3.5 h-3.5" />
                        </button>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
};
