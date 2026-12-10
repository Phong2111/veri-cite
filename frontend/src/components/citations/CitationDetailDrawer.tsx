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
  ShieldCheck,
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

const SURNAME_PARTICLES = new Set([
  'van', 'von', 'de', 'del', 'della', 'der', 'den', 'da', 'di', 'du',
  'la', 'le', 'el', 'al', 'bin', 'ibn', 'st', 'san',
]);

function stripAuthorNoise(name: string): string {
  return (name || '')
    .trim()
    .replace(/^[•▪●○◦\-–—*]+\s*/, '')
    .replace(/(?:,?\s*\b(?:and|&|en|und|et|và)\s+(?:others|andere|cs\.?|cộng\s+sự)\.?|\b(?:et\s+all?\.?|et\s+alii\.?|u\.\s*a\.?))\b/gi, '')
    .replace(/^(?:and|&|và)\s+/i, '')
    .replace(/^(?:en|und)\s+/, '')
    .trim()
    .replace(/[.,; ]+$/, '');
}

function foldCleanTokens(text: string, expandCompactInitials = false): string[] {
  if (!text) return [];
  const folded = text
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/đ/g, 'd')
    .replace(/Đ/g, 'D')
    .replace(/['’`´]/g, '')
    .replace(/[^\w\s]/g, ' ');
  const tokens: string[] = [];
  for (const tok of folded.split(/\s+/).filter(Boolean)) {
    if (expandCompactInitials && tok.length >= 2 && tok.length <= 3 && /^[A-Z]+$/.test(tok)) {
      tokens.push(...tok.toLowerCase().split(''));
    } else {
      tokens.push(tok.toLowerCase());
    }
  }
  return tokens;
}

interface AuthorHypo {
  family: string[];
  given: string[];
  isAsian: boolean;
}

function getAuthorHypotheses(name: string): AuthorHypo[] {
  const raw = stripAuthorNoise(name);
  if (!raw) return [];
  if (raw.includes(',')) {
    const [famPart, ...rest] = raw.split(',');
    return [{
      family: foldCleanTokens(famPart),
      given: foldCleanTokens(rest.join(' '), true),
      isAsian: false,
    }];
  }
  const words = raw.split(/\s+/).filter(Boolean);
  if (words.length === 1) {
    return [{ family: foldCleanTokens(words[0]), given: [], isAsian: false }];
  }
  let famStart = words.length - 1;
  while (famStart > 1) {
    const prev = foldCleanTokens(words[famStart - 1]);
    if (prev.length === 1 && SURNAME_PARTICLES.has(prev[0])) {
      famStart -= 1;
    } else {
      break;
    }
  }
  return [
    {
      family: foldCleanTokens(words.slice(famStart).join(' ')),
      given: foldCleanTokens(words.slice(0, famStart).join(' '), true),
      isAsian: false,
    },
    {
      family: foldCleanTokens(words[0]),
      given: foldCleanTokens(words.slice(1).join(' '), true),
      isAsian: true,
    },
  ];
}

function singleAuthorsMatch(localName: string, matchedName: string): boolean {
  const lClean = stripAuthorNoise(localName);
  const mClean = stripAuthorNoise(matchedName);
  const lToks = foldCleanTokens(lClean);
  const mToks = foldCleanTokens(mClean);
  if (lToks.length === 0 || mToks.length === 0) return false;

  // Exact token set equality (reordering, accents, apostrophes)
  const lSet = Array.from(new Set(lToks)).sort().join(' ');
  const mSet = Array.from(new Set(mToks)).sort().join(' ');
  if (lSet === mSet) return true;

  for (const h1 of getAuthorHypotheses(lClean)) {
    for (const h2 of getAuthorHypotheses(mClean)) {
      const c1 = h1.family.filter(t => !SURNAME_PARTICLES.has(t));
      const c2 = h2.family.filter(t => !SURNAME_PARTICLES.has(t));
      const core1 = c1.length > 0 ? c1 : h1.family;
      const core2 = c2.length > 0 ? c2 : h2.family;
      if (core1.length === 0 || core2.length === 0) continue;
      if (core1.join(' ') !== core2.join(' ')) continue;

      if (h1.given.length === 0 || h2.given.length === 0) return true;
      if (h1.given.join(' ') === h2.given.join(' ')) return true;
      if (Array.from(new Set(h1.given)).sort().join(' ') === Array.from(new Set(h2.given)).sort().join(' ')) return true;

      // Primary given name match (tolerate omitted/abbreviated middle names)
      if (h1.given[0] === h2.given[0]) {
        const common = Math.min(h1.given.length, h2.given.length);
        let tailsOk = true;
        for (let i = 1; i < common; i++) {
          const a = h1.given[i];
          const b = h2.given[i];
          if (a !== b && !(Math.min(a.length, b.length) === 1 && a[0] === b[0])) {
            tailsOk = false;
            break;
          }
        }
        if (tailsOk) return true;
      }

      // Asian / Vietnamese dropped middle name ('Nguyễn Văn An' <-> 'An Nguyen')
      if (
        (h1.isAsian && h1.given.length >= 2 && h2.given.length === 1 && h2.given[0].length >= 2 && h1.given[h1.given.length - 1] === h2.given[0]) ||
        (h2.isAsian && h2.given.length >= 2 && h1.given.length === 1 && h1.given[0].length >= 2 && h2.given[h2.given.length - 1] === h1.given[0])
      ) {
        return true;
      }

      // Initials matching ONLY on given tokens (fixes 'M. Hammer' vs 'Hammer, Michael'!)
      const g1Init = h1.given.map(t => t[0]).join('');
      const g2Init = h2.given.map(t => t[0]).join('');
      const isG1Init = h1.given.every(t => t.length === 1);
      const isG2Init = h2.given.every(t => t.length === 1);
      if (isG1Init || isG2Init) {
        if (g1Init.startsWith(g2Init) || g2Init.startsWith(g1Init)) return true;
        if ((h1.isAsian && h1.given.length >= 2) || (h2.isAsian && h2.given.length >= 2)) {
          if (g1Init.length === g2Init.length && g1Init.length >= 2 && g1Init.split('').sort().join('') === g2Init.split('').sort().join('')) return true;
          if (h1.isAsian && isG2Init && g2Init.length === 1 && g2Init === h1.given[h1.given.length - 1][0]) return true;
          if (h2.isAsian && isG1Init && g1Init.length === 1 && g1Init === h2.given[h2.given.length - 1][0]) return true;
        }
      }
    }
  }
  return false;
}

function isAuthorMismatch(citation: Citation): boolean {
  // Ưu tiên kết quả đối soát chính thức từ backend FuzzyMatcher nếu có
  if (typeof citation.authorMatched === 'boolean') {
    return !citation.authorMatched;
  }
  const localPrimary = citation.primaryAuthor || citation.displayAuthor;
  const matchedPrimary = citation.matchedPrimaryAuthor;
  if (!localPrimary || !matchedPrimary) return false;
  if (singleAuthorsMatch(localPrimary, matchedPrimary)) return false;

  // Kiểm tra danh sách tác giả đầy đủ (tránh báo sai khi thứ tự đồng tác giả khác nhau)
  const localList = (citation.authors || []).filter(a => a && a.trim());
  const matchedList = (citation.matchedAuthors || []).filter(a => a && a.trim());
  if (localList.length > 0 && matchedList.length > 0) {
    let matchedCount = 0;
    const used = new Set<number>();
    for (const loc of localList) {
      const idx = matchedList.findIndex((ext, i) => !used.has(i) && singleAuthorsMatch(loc, ext));
      if (idx >= 0) {
        matchedCount += 1;
        used.add(idx);
      }
    }
    if (matchedCount / localList.length >= 0.5) return false;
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
              {citation.adminOverride && (
                <span
                  className="inline-flex items-center gap-1 text-2xs font-medium px-2 py-0.5 rounded-full"
                  style={{
                    background: 'var(--admin-accent-bg)',
                    border: '1px solid var(--admin-accent-border)',
                    color: 'var(--admin-accent-text)',
                  }}
                >
                  <ShieldCheck className="w-3 h-3" />
                  Admin Reviewed
                </span>
              )}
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
             isAuthorMismatch(citation) && (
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

            {/* Admin Override Banner */}
            {citation.adminOverride && (
              <div
                className="p-4 rounded-xl space-y-1.5"
                style={{
                  background: 'var(--admin-accent-bg)',
                  border: '1px solid var(--admin-accent-border)',
                }}
              >
                <div
                  className="flex items-center justify-between gap-2 text-xs font-semibold"
                  style={{ color: 'var(--admin-accent-text)' }}
                >
                  <span className="flex items-center gap-1.5">
                    <ShieldCheck className="w-4 h-4" />
                    Administrator Review Override
                  </span>
                  <span className="font-mono text-2xs font-normal opacity-80">
                    {citation.adminOverride.originalStatus} → {citation.adminOverride.newStatus}
                  </span>
                </div>
                <p className="text-xs leading-relaxed" style={{ color: 'var(--text-primary)' }}>
                  {citation.adminOverride.reason}
                </p>
                <p className="text-2xs" style={{ color: 'var(--text-muted)' }}>
                  Reviewed by <strong>{citation.adminOverride.reviewerName}</strong>
                  {citation.adminOverride.createdAt
                    ? ` · ${new Date(citation.adminOverride.createdAt).toLocaleString()}`
                    : ''}
                </p>
              </div>
            )}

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
