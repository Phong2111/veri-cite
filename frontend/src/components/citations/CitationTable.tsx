import React, { useState, useMemo } from 'react';
import { Search, ChevronRight, SlidersHorizontal, ShieldCheck } from 'lucide-react';
import { Citation, CitationStatus } from '../../types';
import { CitationBadge } from './CitationBadge';
import { CoAuthorChip } from './CoAuthorChip';
import { Input } from '../ui/Input';
import { EmptyState } from '../ui/EmptyState';
import { useLanguage } from '../../contexts/LanguageContext';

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
  const { t } = useLanguage();

  const filteredCitations = useMemo(() => {
    return citations
      .filter((c) => {
        if (statusFilter !== 'ALL' && c.status !== statusFilter) return false;
        if (!searchQuery.trim()) return true;
        const q = searchQuery.toLowerCase();
        return (
          c.marker.toLowerCase().includes(q) ||
          c.title.toLowerCase().includes(q) ||
          (c.primaryAuthor && c.primaryAuthor.toLowerCase().includes(q)) ||
          (c.displayAuthor && c.displayAuthor.toLowerCase().includes(q)) ||
          c.authors.some((a) => a.toLowerCase().includes(q)) ||
          (c.doi && c.doi.toLowerCase().includes(q)) ||
          c.citationText.toLowerCase().includes(q)
        );
      })
      .sort((a, b) => {
        if (sortBy === 'similarity') return (b.semanticSimilarity ?? -1) - (a.semanticSimilarity ?? -1);
        if (sortBy === 'status') {
          const p: Record<CitationStatus, number> = { HALLUCINATED: 3, SUSPICIOUS: 2, METADATA_MISMATCH: 1, UNVERIFIED: 0, UNVERIFIABLE: 0, VERIFIED: -1 };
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
    { key: 'ALL', label: t('common.all'), count: counts.all },
    { key: 'VERIFIED', label: t('status.VERIFIED'), count: counts.verified },
    { key: 'SUSPICIOUS', label: t('status.SUSPICIOUS'), count: counts.suspicious },
    { key: 'HALLUCINATED', label: t('status.HALLUCINATED'), count: counts.hallucinated },
  ];

  const getSimColor = (pct: number) =>
    pct >= 70 ? 'var(--status-verified)' : pct >= 45 ? 'var(--status-suspicious)' : 'var(--status-hallucinated)';

  return (
    <div className="space-y-3">
      {/* Controls */}
      <div className="flex flex-col sm:flex-row gap-3 items-stretch sm:items-center justify-between">
        {/* Underline filter tabs */}
        <div className="flex gap-0" style={{ borderBottom: '1px solid var(--border-subtle)' }}>
          {filterTabs.map((tab) => (
            <button
              key={tab.key}
              onClick={() => setStatusFilter(tab.key as 'ALL' | CitationStatus)}
              className="px-3 py-2 text-xs font-medium transition-all whitespace-nowrap"
              style={{
                color: statusFilter === tab.key ? 'var(--text-primary)' : 'var(--text-muted)',
                borderBottom: statusFilter === tab.key ? '1px solid var(--text-primary)' : '1px solid transparent',
                marginBottom: '-1px',
              }}
            >
              {tab.label}
              <span
                className="ml-1 text-2xs font-mono"
                style={{ color: statusFilter === tab.key ? 'var(--text-secondary)' : 'var(--text-xmuted)' }}
              >
                {tab.count}
              </span>
            </button>
          ))}
        </div>

        <div className="flex items-center gap-2">
          <div className="w-52">
            <Input
              id="citations-search"
              type="text"
              placeholder={t('citations.searchPlaceholder')}
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              leftIcon={<Search className="w-3.5 h-3.5" />}
            />
          </div>
          <div
            className="flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg text-xs flex-shrink-0"
            style={{
              background: 'rgba(255,255,255,0.04)',
              border: '1px solid var(--border-subtle)',
              color: 'var(--text-muted)',
            }}
          >
            <SlidersHorizontal className="w-3 h-3" />
            <select
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value as 'index' | 'similarity' | 'status')}
              className="bg-transparent text-xs focus:outline-none cursor-pointer"
              style={{ colorScheme: 'dark', color: 'var(--text-muted)' }}
            >
              <option value="index">{t('citations.sort.index')}</option>
              <option value="similarity">{t('citations.sort.similarity')}</option>
              <option value="status">{t('citations.sort.status')}</option>
            </select>
          </div>
        </div>
      </div>

      {/* Table */}
      {filteredCitations.length === 0 ? (
        <EmptyState
          icon={<Search className="w-6 h-6" />}
          title={t('citations.emptyTitle')}
          description={t('citations.emptyDesc')}
          actionLabel={t('common.reset')}
          onAction={() => { setStatusFilter('ALL'); setSearchQuery(''); }}
        />
      ) : (
        <div className="rounded-xl overflow-hidden" style={{ border: '1px solid var(--border-subtle)' }}>
          <div className="overflow-x-auto">
            <table className="w-full text-xs border-collapse">
              <thead>
                <tr style={{ borderBottom: '1px solid var(--border-subtle)', background: 'rgba(255,255,255,0.015)' }}>
                  {[
                    '#',
                    t('citations.col.marker'),
                    t('citations.col.source'),
                    t('citations.col.semantic'),
                    t('citations.col.status'),
                    '',
                  ].map((h, i) => (
                    <th
                      key={i}
                      className={`py-2.5 px-4 font-medium text-2xs uppercase tracking-wider text-left ${
                        i === 0 ? 'text-center w-10' : i === 3 ? 'w-36' : i === 4 ? 'w-32' : i === 5 ? 'text-right w-14' : ''
                      }`}
                      style={{ color: 'var(--text-xmuted)' }}
                    >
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
                      className={`cursor-pointer group transition-all ${isSelected ? 'table-row-selected' : 'table-row'}`}
                    >
                      <td className="py-3 px-4 text-center font-mono text-2xs" style={{ color: 'var(--text-xmuted)' }}>
                        {index + 1}
                      </td>

                      <td className="py-3 px-4">
                        <div className="font-medium transition-colors group-hover:text-white" style={{ color: 'var(--text-secondary)' }}>
                          {citation.marker}
                        </div>
                        <div className="flex items-center gap-1.5 mt-0.5 flex-wrap">
                          <span className="text-2xs line-clamp-1" style={{ color: 'var(--text-muted)' }}>
                            {citation.displayAuthor || citation.primaryAuthor || (citation.authors.length > 0 ? citation.authors[0] : t('common.unknownAuthor'))}{citation.year ? ` (${citation.year})` : ''}
                          </span>
                          <CoAuthorChip
                            authors={citation.authors}
                            primaryAuthor={citation.displayAuthor || citation.primaryAuthor || (citation.authors.length > 0 ? citation.authors[0] : null)}
                            size="xs"
                          />
                        </div>
                      </td>

                      <td className="py-3 px-4 max-w-[240px]">
                        <div className="font-medium line-clamp-1 transition-colors group-hover:text-white" style={{ color: 'var(--text-secondary)' }}>
                          {citation.title}
                        </div>
                        {citation.venue && (
                          <div className="text-2xs italic mt-0.5 line-clamp-1" style={{ color: 'var(--text-muted)' }}>
                            {citation.venue}
                          </div>
                        )}
                      </td>

                      <td className="py-3 px-4">
                        {simPercent !== null ? (
                          <div className="space-y-1">
                            <span className="font-mono font-semibold text-xs" style={{ color: getSimColor(simPercent) }}>
                              {simPercent}%
                            </span>
                            <div className="w-16 h-1 rounded-full overflow-hidden" style={{ background: 'var(--border-subtle)' }}>
                              <div
                                className="h-full rounded-full"
                                style={{ width: `${simPercent}%`, background: getSimColor(simPercent) }}
                              />
                            </div>
                          </div>
                        ) : (
                          <span className="font-mono" style={{ color: 'var(--text-xmuted)' }}>—</span>
                        )}
                      </td>

                      <td className="py-3 px-4">
                        <div className="flex flex-col items-start gap-1">
                          <CitationBadge status={citation.status} size="sm" />
                          {citation.adminOverride && (
                            <span
                              className="inline-flex items-center gap-1 text-[10px] font-medium px-1.5 py-0.5 rounded"
                              style={{
                                background: 'var(--admin-accent-bg)',
                                border: '1px solid var(--admin-accent-border)',
                                color: 'var(--admin-accent-text)',
                              }}
                              title={`Reviewed by ${citation.adminOverride.reviewerName}: ${citation.adminOverride.reason}`}
                            >
                              <ShieldCheck className="w-2.5 h-2.5" />
                              {t('citations.adminReviewed')}
                            </span>
                          )}
                        </div>
                      </td>

                      <td className="py-3 px-4 text-right">
                        <button
                          onClick={(e) => { e.stopPropagation(); onSelectCitation(citation); }}
                          className="inline-flex items-center gap-0.5 text-2xs font-medium transition-colors group-hover:text-white"
                          style={{ color: 'var(--text-muted)' }}
                        >
                          {t('common.view')}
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
