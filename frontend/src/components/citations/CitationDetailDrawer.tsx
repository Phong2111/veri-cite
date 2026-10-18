import React, { useState } from 'react';
import {
  X,
  ExternalLink,
  CheckCircle2,
  AlertTriangle,
  XCircle,
  ChevronDown,
  ChevronUp,
  BookOpen,
  FileText,
  Search,
  Cpu,
  HelpCircle,
} from 'lucide-react';
import { Citation, CitationStatus } from '../../types';
import { CitationBadge } from './CitationBadge';
import { CoAuthorChip } from './CoAuthorChip';
import { Button } from '../ui/Button';

interface CitationDetailDrawerProps {
  citation: Citation | null;
  citationIndex?: number;
  isOpen: boolean;
  onClose: () => void;
}

function foldAuthorForComparison(name: string): string[] {
  if (!name) return [];
  const clean = name.replace(/\b(et\s+al\.?|and\s+others)\b/gi, '').trim();
  const folded = clean
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/đ/g, 'd')
    .replace(/Đ/g, 'd')
    .toLowerCase();
  return folded.replace(/[^\w\s]/g, ' ').split(/\s+/).filter(Boolean);
}

function isAuthorMismatch(localName?: string, matchedName?: string): boolean {
  if (!localName || !matchedName) return false;
  const lTokens = foldAuthorForComparison(localName);
  const mTokens = foldAuthorForComparison(matchedName);
  if (lTokens.length === 0 || mTokens.length === 0) return false;

  // Exact token set equality (e.g. "Ashish Vaswani" vs "Vaswani, Ashish", "Tomas" vs "Tomáš")
  const lSorted = [...lTokens].sort().join(' ');
  const mSorted = [...mTokens].sort().join(' ');
  if (lSorted === mSorted) return false;

  // Single word author subset (e.g. "Vaswani" vs "Vaswani, Ashish")
  if (lTokens.length === 1 && mTokens.includes(lTokens[0])) return false;
  if (mTokens.length === 1 && lTokens.includes(mTokens[0])) return false;

  // Initials matching (e.g. "A. Vaswani" vs "Ashish Vaswani")
  const lLast = lTokens[lTokens.length - 1];
  const mLast = mTokens[mTokens.length - 1];
  const lFirst = lTokens[0];
  const mFirst = mTokens[0];
  const surnameMatch = (lLast === mLast) || (lFirst === mFirst) || (lLast === mFirst) || (lFirst === mLast);
  if (surnameMatch) {
    const lInitials = lTokens.map(t => t[0]).join('');
    const mInitials = mTokens.map(t => t[0]).join('');
    if (lInitials.startsWith(mInitials) || mInitials.startsWith(lInitials)) {
      return false;
    }
  }

  return true;
}

export const CitationDetailDrawer: React.FC<CitationDetailDrawerProps> = ({
  citation,
  citationIndex = 1,
  isOpen,
  onClose,
}) => {
  const [showTechnical, setShowTechnical] = useState(false);

  if (!isOpen || !citation) return null;

  const effectiveThreshold = citation.similarityThreshold ?? 0.45;
  const thresholdPercent = Math.round(effectiveThreshold * 100);

  const simPercent = citation.semanticSimilarity !== undefined && citation.semanticSimilarity !== null
    ? Math.round(citation.semanticSimilarity * 100) : null;
  const metaPercent = citation.metadataSimilarity !== undefined && citation.metadataSimilarity !== null
    ? Math.round(citation.metadataSimilarity * 100) : null;

  const statusConfig: Record<CitationStatus, { color: string; bg: string; border: string; icon: React.ReactNode; label: string }> = {
    VERIFIED:          { color: 'var(--status-verified)',    bg: 'var(--status-verified-bg)',    border: 'var(--status-verified-border)',    icon: <CheckCircle2 className="w-4 h-4" />, label: 'Source and context verified' },
    SUSPICIOUS:        { color: 'var(--status-suspicious)',  bg: 'var(--status-suspicious-bg)',  border: 'var(--status-suspicious-border)',  icon: <AlertTriangle className="w-4 h-4" />, label: 'Possible context mismatch' },
    HALLUCINATED:      { color: 'var(--status-hallucinated)',bg: 'var(--status-hallucinated-bg)',border: 'var(--status-hallucinated-border)',icon: <XCircle className="w-4 h-4" />, label: 'Fabricated citation detected' },
    METADATA_MISMATCH: { color: 'var(--status-mismatch)',   bg: 'rgba(249,115,22,0.07)',        border: 'rgba(249,115,22,0.18)',           icon: <AlertTriangle className="w-4 h-4" />, label: 'Metadata mismatch detected' },
    UNVERIFIABLE:      { color: 'var(--text-muted)',         bg: 'rgba(255,255,255,0.03)',        border: 'var(--border-subtle)',            icon: <Search className="w-4 h-4" />, label: 'Unverifiable source' },
    UNVERIFIED:        { color: '#94a3b8',                  bg: 'rgba(148,163,184,0.05)',       border: 'rgba(148,163,184,0.18)',          icon: <HelpCircle className="w-4 h-4" />, label: 'Unverified source (API error/coverage)' },
  };

  const cfg = statusConfig[citation.status] || statusConfig.UNVERIFIABLE;
  const simColor = simPercent === null
    ? 'var(--text-muted)'
    : simPercent >= (citation.similarityHighThreshold ? Math.round(citation.similarityHighThreshold * 100) : 65)
    ? 'var(--status-verified)'
    : simPercent >= thresholdPercent
    ? 'var(--status-suspicious)'
    : 'var(--status-hallucinated)';

  const nliSupportColor = citation.nliLabel === 'entailment'
    ? 'var(--status-verified)'
    : citation.nliLabel === 'contradiction'
    ? 'var(--status-hallucinated)'
    : 'var(--text-secondary)';

  return (
    <div className="fixed inset-0 z-50 overflow-hidden">
      {/* Backdrop */}
      <div
        className="fixed inset-0 animate-fade-in"
        style={{ background: 'rgba(0,0,0,0.7)' }}
        onClick={onClose}
      />

      {/* Drawer */}
      <div className="fixed inset-y-0 right-0 max-w-full flex pl-10">
        <div
          className="w-screen max-w-xl flex flex-col animate-slide-left"
          style={{
            background: 'var(--bg-surface)',
            borderLeft: '1px solid var(--border-subtle)',
            boxShadow: '-20px 0 60px rgba(0,0,0,0.4)',
          }}
        >
          {/* Header */}
          <div
            className="px-5 py-3.5 flex items-center justify-between flex-shrink-0"
            style={{ borderBottom: '1px solid var(--border-subtle)' }}
          >
            <div className="flex items-center gap-2.5">
              <span
                className="font-mono text-2xs font-medium px-2 py-0.5 rounded"
                style={{
                  background: 'rgba(255,255,255,0.05)',
                  border: '1px solid var(--border-subtle)',
                  color: 'var(--text-muted)',
                }}
              >
                #{citationIndex}
              </span>
              <CitationBadge status={citation.status} />
            </div>
            <button
              id="drawer-close-btn"
              onClick={onClose}
              className="p-1.5 rounded-md transition-colors"
              style={{ color: 'var(--text-muted)' }}
              aria-label="Close"
              onMouseEnter={(e) => (e.currentTarget.style.color = 'var(--text-primary)')}
              onMouseLeave={(e) => (e.currentTarget.style.color = 'var(--text-muted)')}
            >
              <X className="w-4 h-4" />
            </button>
          </div>

          {/* Body */}
          <div className="flex-1 overflow-y-auto px-5 py-5 space-y-4">

            {/* Title + Primary Author */}
            <div>
              <h3 className="text-sm font-semibold leading-snug" style={{ color: 'var(--text-primary)' }}>
                {citation.title}
              </h3>
              <div className="mt-1 flex items-center gap-2 flex-wrap">
                <p className="text-xs" style={{ color: 'var(--text-secondary)' }}>
                  {citation.displayAuthor || citation.primaryAuthor || (citation.authors.length > 0 ? citation.authors[0] : 'Unknown Author')}{citation.year ? ` · ${citation.year}` : ''}
                </p>
                <CoAuthorChip
                  authors={citation.authors}
                  primaryAuthor={citation.displayAuthor || citation.primaryAuthor || (citation.authors.length > 0 ? citation.authors[0] : null)}
                  size="sm"
                />
              </div>
              {citation.venue && (
                <p className="text-2xs italic mt-0.5" style={{ color: 'var(--text-muted)' }}>
                  {citation.venue}
                </p>
              )}
            </div>

            {/* Author discrepancy comparison if cited author differs from source paper */}
            {citation.matchedPrimaryAuthor && (citation.primaryAuthor || citation.displayAuthor) &&
             isAuthorMismatch(citation.primaryAuthor || citation.displayAuthor, citation.matchedPrimaryAuthor) && (
              <div
                className="p-3 rounded-lg text-xs flex items-start gap-2.5"
                style={{
                  background: 'rgba(249,115,22,0.08)',
                  border: '1px solid rgba(249,115,22,0.25)',
                  color: 'var(--status-mismatch)',
                }}
              >
                <AlertTriangle className="w-4 h-4 flex-shrink-0 mt-0.5" />
                <div className="space-y-1">
                  <p className="font-medium text-xs">Sai lệch tác giả so với nguồn đối chiếu:</p>
                  <p className="text-2xs" style={{ color: 'var(--text-secondary)' }}>
                    Tác giả trong bài: <span className="font-mono font-medium" style={{ color: 'var(--text-primary)' }}>{citation.displayAuthor || citation.primaryAuthor}</span>
                  </p>
                  <p className="text-2xs" style={{ color: 'var(--text-secondary)' }}>
                    Tác giả nguồn đối chiếu: <span className="font-mono font-medium" style={{ color: 'var(--text-primary)' }}>{citation.matchedPrimaryAuthor}</span>
                  </p>
                </div>
              </div>
            )}

            {/* Language Warning Notice if any */}
            {citation.languageWarning && (
              <div
                className="p-3 rounded-lg text-xs flex items-start gap-2"
                style={{
                  background: 'rgba(234,179,8,0.08)',
                  border: '1px solid rgba(234,179,8,0.25)',
                  color: '#fbbf24',
                }}
              >
                <AlertTriangle className="w-4 h-4 flex-shrink-0 mt-0.5" />
                <p className="leading-relaxed">{citation.languageWarning}</p>
              </div>
            )}

            {/* Context status note if provider lacks abstract */}
            {citation.contextStatus === 'UNVERIFIABLE_NO_ABSTRACT' && (
              <div
                className="p-3 rounded-lg text-xs flex items-start gap-2"
                style={{
                  background: 'rgba(148,163,184,0.06)',
                  border: '1px solid rgba(148,163,184,0.2)',
                  color: 'var(--text-secondary)',
                }}
              >
                <HelpCircle className="w-4 h-4 flex-shrink-0 mt-0.5 text-muted" />
                <p className="leading-relaxed">
                  Cơ sở dữ liệu học thuật không cung cấp tóm tắt (abstract). Hệ thống không kết luận sai lệch mà ghi nhận trạng thái thiếu dữ liệu đối soát nội dung.
                </p>
              </div>
            )}

            {/* Verification grid */}
            <div
              className="rounded-xl p-4"
              style={{ background: 'rgba(255,255,255,0.025)', border: '1px solid var(--border-subtle)' }}
            >
              <p className="text-2xs font-medium uppercase tracking-widest mb-3" style={{ color: 'var(--text-xmuted)' }}>
                Integrity verification
              </p>
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
                {[
                  { label: 'Source found', value: citation.existenceVerified ? 'Yes' : 'No', color: citation.existenceVerified ? 'var(--status-verified)' : 'var(--status-hallucinated)' },
                  { label: 'Title match', value: metaPercent !== null && metaPercent > 0 ? `${metaPercent}%` : '—', color: 'var(--text-secondary)' },
                  { label: 'Semantic cosine', value: simPercent !== null ? `${simPercent}%` : '—', color: simColor },
                  { label: 'NLI support', value: citation.nliLabel ? citation.nliLabel.toUpperCase() : '—', color: nliSupportColor },
                ].map((item, i) => (
                  <div
                    key={i}
                    className="p-3 rounded-lg text-center"
                    style={{ background: 'rgba(255,255,255,0.02)', border: '1px solid var(--border-subtle)' }}
                  >
                    <span className="block text-2xs mb-1" style={{ color: 'var(--text-xmuted)' }}>{item.label}</span>
                    <span className="text-xs font-mono font-semibold" style={{ color: item.color }}>{item.value}</span>
                  </div>
                ))}
              </div>

              {simPercent !== null && (
                <div className="mt-4 pt-3" style={{ borderTop: '1px solid var(--border-subtle)' }}>
                  <div className="flex justify-between text-xs mb-2">
                    <span style={{ color: 'var(--text-muted)' }}>Semantic cosine similarity</span>
                    <span className="font-mono font-semibold" style={{ color: simColor }}>{simPercent}%</span>
                  </div>
                  <div className="h-1 rounded-full overflow-hidden" style={{ background: 'var(--border-subtle)' }}>
                    <div
                      className="h-full rounded-full transition-all duration-700"
                      style={{ width: `${simPercent}%`, background: simColor }}
                    />
                  </div>
                  <div className="flex justify-between text-2xs font-mono mt-1.5" style={{ color: 'var(--text-xmuted)' }}>
                    <span>0%</span>
                    <span>threshold: {thresholdPercent}%</span>
                    <span>100%</span>
                  </div>
                  <p className="mt-2 text-2xs leading-normal" style={{ color: 'var(--text-xmuted)' }}>
                    Cosine similarity đo độ tương đồng từ vựng/chủ đề; mô hình NLI Cross-Encoder kiểm tra tính hỗ trợ thực tế của phát biểu.
                  </p>
                </div>
              )}
            </div>

            {/* Verdict note */}
            <div
              className="p-4 rounded-xl"
              style={{ background: cfg.bg, border: `1px solid ${cfg.border}` }}
            >
              <div className="flex items-center gap-2 mb-2 text-xs font-medium" style={{ color: cfg.color }}>
                {cfg.icon}
                <span>{cfg.label}</span>
              </div>
              <p className="text-xs leading-relaxed" style={{ color: 'var(--text-secondary)' }}>
                {citation.explanation}
              </p>
            </div>

            {/* In-text claim */}
            <div
              className="rounded-xl overflow-hidden"
              style={{ background: 'rgba(255,255,255,0.02)', border: '1px solid var(--border-subtle)' }}
            >
              <div
                className="flex items-center gap-2 px-4 py-2.5 text-xs font-medium"
                style={{ borderBottom: '1px solid var(--border-subtle)', color: 'var(--text-secondary)' }}
              >
                <FileText className="w-3.5 h-3.5" />
                In-text context
              </div>
              <blockquote
                className="px-4 py-3 text-xs italic leading-relaxed"
                style={{
                  borderLeft: '2px solid var(--border-default)',
                  margin: '12px',
                  color: 'var(--text-secondary)',
                }}
              >
                "{citation.claimSentence}"
              </blockquote>
            </div>

            {/* Source or search attempts */}
            {citation.sourceAbstract ? (
              <div
                className="rounded-xl overflow-hidden"
                style={{ background: 'rgba(255,255,255,0.02)', border: '1px solid var(--border-subtle)' }}
              >
                <div
                  className="flex items-center gap-2 px-4 py-2.5 text-xs font-medium"
                  style={{ borderBottom: '1px solid var(--border-subtle)', color: 'var(--text-secondary)' }}
                >
                  <BookOpen className="w-3.5 h-3.5" />
                  Source abstract
                </div>
                <p className="px-4 py-3 text-xs leading-relaxed max-h-36 overflow-y-auto" style={{ color: 'var(--text-muted)' }}>
                  {citation.sourceAbstract}
                </p>
              </div>
            ) : (
              <div
                className="rounded-xl overflow-hidden"
                style={{ background: 'var(--status-hallucinated-bg)', border: '1px solid var(--status-hallucinated-border)' }}
              >
                <div
                  className="flex items-center gap-2 px-4 py-2.5 text-xs font-medium"
                  style={{ borderBottom: '1px solid var(--status-hallucinated-border)', color: 'var(--status-hallucinated)' }}
                >
                  <Search className="w-3.5 h-3.5" />
                  Database search (no match)
                </div>
                <div className="p-3 space-y-1.5">
                  {(citation.searchAttempts || [
                    { source: 'Semantic Scholar API', status: 'NOT_FOUND' },
                    { source: 'CrossRef REST API', status: 'NOT_FOUND' },
                    { source: 'OpenAlex API', status: 'NOT_FOUND' },
                  ]).map((attempt, idx) => (
                    <div
                      key={idx}
                      className="flex items-center justify-between px-3 py-2 rounded-lg"
                      style={{ background: 'rgba(255,255,255,0.03)', border: '1px solid var(--border-subtle)' }}
                    >
                      <span className="text-xs" style={{ color: 'var(--text-muted)' }}>{attempt.source}</span>
                      <span className="text-2xs font-medium flex items-center gap-1" style={{ color: 'var(--status-hallucinated)' }}>
                        <XCircle className="w-3 h-3" /> No record
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Technical details (collapsible) */}
            <div className="rounded-xl overflow-hidden" style={{ border: '1px solid var(--border-subtle)' }}>
              <button
                onClick={() => setShowTechnical(!showTechnical)}
                className="w-full px-4 py-3 flex items-center justify-between text-xs font-medium transition-colors"
                style={{
                  background: 'rgba(255,255,255,0.02)',
                  color: showTechnical ? 'var(--text-secondary)' : 'var(--text-muted)',
                }}
              >
                <span className="flex items-center gap-2">
                  <Cpu className="w-3.5 h-3.5" />
                  Technical analysis details
                </span>
                {showTechnical ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
              </button>

              {showTechnical && (
                <div className="px-4 py-3 space-y-0" style={{ borderTop: '1px solid var(--border-subtle)' }}>
                  {[
                    ['Primary author (cited)', citation.displayAuthor || citation.primaryAuthor || 'Unknown Author'],
                    ...(citation.matchedPrimaryAuthor ? [['Primary author (matched)', citation.matchedPrimaryAuthor]] : []),
                    ['API source', citation.apiSource || 'N/A (Unresolved)'],
                    ['Matching method', 'Levenshtein + Sentence-BERT (MiniLM-L6-v2)'],
                    ['Metadata score', citation.metadataSimilarity?.toFixed(2) ?? '0.00'],
                    ['Semantic cosine', citation.semanticSimilarity?.toFixed(2) ?? '0.00'],
                    ['Configured threshold', effectiveThreshold.toFixed(2)],
                    ['NLI label', citation.nliLabel?.toUpperCase() || 'N/A'],
                    ['NLI entailment prob', citation.nliEntailmentProb !== undefined ? `${(citation.nliEntailmentProb * 100).toFixed(1)}%` : 'N/A'],
                    ['NLI contradiction prob', citation.nliContradictionProb !== undefined ? `${(citation.nliContradictionProb * 100).toFixed(1)}%` : 'N/A'],
                    ['Context status', citation.contextStatus || 'NORMAL'],
                    ['Decision rule', citation.decisionRule || 'RULE_EVALUATED'],
                  ].map(([label, value]) => (
                    <div
                      key={label}
                      className="flex justify-between items-center py-2 text-xs"
                      style={{ borderBottom: '1px solid var(--border-subtle)' }}
                    >
                      <span style={{ color: 'var(--text-muted)' }}>{label}</span>
                      <span className="font-mono text-2xs" style={{ color: 'var(--text-secondary)' }}>{value}</span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>

          {/* Footer */}
          <div
            className="px-5 py-3.5 flex items-center justify-between gap-3 flex-shrink-0"
            style={{ borderTop: '1px solid var(--border-subtle)' }}
          >
            <Button variant="ghost" size="sm" onClick={onClose}>Close</Button>
            {citation.url || citation.doi ? (
              <a href={citation.url || `https://doi.org/${citation.doi}`} target="_blank" rel="noopener noreferrer">
                <Button size="sm" rightIcon={<ExternalLink className="w-3.5 h-3.5" />}>
                  View source
                </Button>
              </a>
            ) : (
              <Button size="sm" disabled>Source unavailable</Button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
