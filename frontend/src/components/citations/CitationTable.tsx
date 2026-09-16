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

  // Filter & Search Logic
  const filteredCitations = useMemo(() => {
    return citations
      .filter((c) => {
        // Status filter
        if (statusFilter !== 'ALL' && c.status !== statusFilter) {
          return false;
        }
        // Search query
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
        if (sortBy === 'similarity') {
          return (b.semanticSimilarity ?? -1) - (a.semanticSimilarity ?? -1);
        }
        if (sortBy === 'status') {
          const priority: Record<CitationStatus, number> = {
            HALLUCINATED: 3,
            SUSPICIOUS: 2,
            METADATA_MISMATCH: 1,
            UNVERIFIABLE: 0,
            VERIFIED: -1,
          };
          return priority[b.status] - priority[a.status];
        }
        return 0; // index/natural order
      });
  }, [citations, statusFilter, searchQuery, sortBy]);

  // Counts for tabs
  const counts = useMemo(() => {
    return {
      all: citations.length,
      verified: citations.filter((c) => c.status === 'VERIFIED').length,
      suspicious: citations.filter((c) => c.status === 'SUSPICIOUS').length,
      hallucinated: citations.filter((c) => c.status === 'HALLUCINATED').length,
    };
  }, [citations]);

  return (
    <div className="space-y-4">
      {/* Controls: Search, Filters, Sort */}
      <div className="flex flex-col sm:flex-row gap-3 items-stretch sm:items-center justify-between">
        {/* Filter Pills */}
        <div className="inline-flex rounded-lg bg-slate-100 p-0.5 self-start overflow-x-auto max-w-full">
          <button
            onClick={() => setStatusFilter('ALL')}
            className={`px-3 py-1.5 text-xs font-medium rounded-md transition-colors whitespace-nowrap ${
              statusFilter === 'ALL'
                ? 'bg-white text-slate-800 shadow-xs'
                : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            All ({counts.all})
          </button>
          <button
            onClick={() => setStatusFilter('VERIFIED')}
            className={`px-3 py-1.5 text-xs font-medium rounded-md transition-colors whitespace-nowrap ${
              statusFilter === 'VERIFIED'
                ? 'bg-white text-emerald-700 shadow-xs'
                : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            Verified ({counts.verified})
          </button>
          <button
            onClick={() => setStatusFilter('SUSPICIOUS')}
            className={`px-3 py-1.5 text-xs font-medium rounded-md transition-colors whitespace-nowrap ${
              statusFilter === 'SUSPICIOUS'
                ? 'bg-white text-amber-800 shadow-xs'
                : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            Suspicious ({counts.suspicious})
          </button>
          <button
            onClick={() => setStatusFilter('HALLUCINATED')}
            className={`px-3 py-1.5 text-xs font-medium rounded-md transition-colors whitespace-nowrap ${
              statusFilter === 'HALLUCINATED'
                ? 'bg-white text-rose-700 shadow-xs'
                : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            Hallucinated ({counts.hallucinated})
          </button>
        </div>

        {/* Search & Sort */}
        <div className="flex items-center gap-2">
          <div className="w-56 sm:w-64">
            <Input
              type="text"
              placeholder="Search citations, authors..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              leftIcon={<Search className="w-3.5 h-3.5" />}
              className="py-1.5 text-xs"
            />
          </div>

          <div className="flex items-center gap-1 text-xs text-slate-500 border border-slate-200 rounded-lg px-2.5 py-1.5 bg-white">
            <SlidersHorizontal className="w-3.5 h-3.5 text-slate-400" />
            <select
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value as any)}
              aria-label="Sort citations by"
              className="bg-transparent text-xs font-medium text-slate-700 focus:outline-none cursor-pointer"
            >
              <option value="index">Default order</option>
              <option value="similarity">Similarity score</option>
              <option value="status">Risk severity</option>
            </select>
          </div>
        </div>
      </div>

      {/* Table Container */}
      {filteredCitations.length === 0 ? (
        <EmptyState
          icon={<Search className="w-6 h-6" />}
          title="No citations match your filter"
          description="Try adjusting your search keywords or switching filter tabs."
          actionLabel="Reset filters"
          onAction={() => {
            setStatusFilter('ALL');
            setSearchQuery('');
          }}
        />
      ) : (
        <div className="overflow-x-auto rounded-xl border border-slate-200/80 bg-white shadow-subtle">
          <table className="w-full text-left text-xs border-collapse">
            <thead>
              <tr className="border-b border-slate-100 bg-slate-50/80 text-slate-500 uppercase tracking-wider font-semibold">
                <th className="py-2.5 px-3 w-12 text-center">#</th>
                <th className="py-2.5 px-4 w-52">Citation</th>
                <th className="py-2.5 px-4">Referenced Source</th>
                <th className="py-2.5 px-4 w-36">Semantic Match</th>
                <th className="py-2.5 px-4 w-32">Status</th>
                <th className="py-2.5 px-3 w-20 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {filteredCitations.map((citation, index) => {
                const isSelected = citation.id === selectedCitationId;
                const simPercent =
                  citation.semanticSimilarity !== undefined
                    ? Math.round(citation.semanticSimilarity * 100)
                    : null;

                return (
                  <tr
                    key={citation.id}
                    onClick={() => onSelectCitation(citation)}
                    className={`group cursor-pointer transition-colors ${
                      isSelected
                        ? 'bg-blue-50/60'
                        : 'hover:bg-slate-50/70'
                    }`}
                  >
                    <td className="py-3 px-3 text-center text-slate-400 font-mono text-xs">
                      #{index + 1}
                    </td>

                    <td className="py-3 px-4">
                      <div className="font-semibold text-slate-800">
                        {citation.marker}
                      </div>
                      <div className="text-slate-500 line-clamp-1 mt-0.5 text-2xs">
                        {citation.authors.join(', ')}
                        {citation.year ? ` (${citation.year})` : ''}
                      </div>
                    </td>

                    <td className="py-3 px-4">
                      <div className="font-medium text-slate-800 line-clamp-1 group-hover:text-blue-600 transition-colors">
                        {citation.title}
                      </div>
                      {citation.venue && (
                        <div className="text-slate-400 line-clamp-1 mt-0.5 text-2xs italic">
                          {citation.venue}
                        </div>
                      )}
                    </td>

                    <td className="py-3 px-4">
                      {simPercent !== null ? (
                        <div className="space-y-1">
                          <div className="flex justify-between items-center text-xs">
                            <span
                              className={`font-semibold ${
                                simPercent >= 70
                                  ? 'text-emerald-700'
                                  : simPercent >= 45
                                  ? 'text-amber-700'
                                  : 'text-rose-700'
                              }`}
                            >
                              {simPercent}%
                            </span>
                          </div>
                          <div className="w-24 h-1.5 rounded-full bg-slate-100 overflow-hidden">
                            <div
                              className={`h-full rounded-full transition-all ${
                                simPercent >= 70
                                  ? 'bg-emerald-500'
                                  : simPercent >= 45
                                  ? 'bg-amber-500'
                                  : 'bg-rose-500'
                              }`}
                              style={{ width: `${simPercent}%` }}
                            />
                          </div>
                        </div>
                      ) : (
                        <span className="text-slate-300 font-mono">—</span>
                      )}
                    </td>

                    <td className="py-3 px-4">
                      <CitationBadge status={citation.status} size="sm" />
                    </td>

                    <td className="py-3 px-3 text-right">
                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          onSelectCitation(citation);
                        }}
                        className="inline-flex items-center gap-1 text-xs font-medium text-blue-600 hover:text-blue-800 group-hover:underline"
                      >
                        <span>View</span>
                        <ChevronRight className="w-3 h-3" />
                      </button>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};
