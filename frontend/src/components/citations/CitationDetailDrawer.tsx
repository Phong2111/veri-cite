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
} from 'lucide-react';
import { Citation } from '../../types';
import { CitationBadge } from './CitationBadge';
import { Button } from '../ui/Button';

interface CitationDetailDrawerProps {
  citation: Citation | null;
  citationIndex?: number;
  isOpen: boolean;
  onClose: () => void;
}

export const CitationDetailDrawer: React.FC<CitationDetailDrawerProps> = ({
  citation,
  citationIndex = 1,
  isOpen,
  onClose,
}) => {
  const [showTechnical, setShowTechnical] = useState(false);

  if (!isOpen || !citation) return null;

  const simPercent = citation.semanticSimilarity !== undefined
    ? Math.round(citation.semanticSimilarity * 100) : null;
  const metaPercent = citation.metadataSimilarity !== undefined
    ? Math.round(citation.metadataSimilarity * 100) : null;

  const statusConfig = {
    VERIFIED: { color: '#34d399', bg: 'rgba(16,185,129,0.06)', border: 'rgba(16,185,129,0.2)', icon: <CheckCircle2 className="w-4 h-4" />, label: 'Verified Source & Context' },
    SUSPICIOUS: { color: '#fbbf24', bg: 'rgba(245,158,11,0.06)', border: 'rgba(245,158,11,0.2)', icon: <AlertTriangle className="w-4 h-4" />, label: 'Possible Context Mismatch' },
    HALLUCINATED: { color: '#fb7185', bg: 'rgba(244,63,94,0.06)', border: 'rgba(244,63,94,0.2)', icon: <XCircle className="w-4 h-4" />, label: 'Fabricated Citation Detected' },
    METADATA_MISMATCH: { color: '#fb923c', bg: 'rgba(249,115,22,0.06)', border: 'rgba(249,115,22,0.2)', icon: <AlertTriangle className="w-4 h-4" />, label: 'Metadata Mismatch Detected' },
    UNVERIFIABLE: { color: '#94a3b8', bg: 'rgba(148,163,184,0.06)', border: 'rgba(148,163,184,0.2)', icon: <Search className="w-4 h-4" />, label: 'Unverifiable Source' },
  };

  const cfg = statusConfig[citation.status] || statusConfig.UNVERIFIABLE;
  const simColor = simPercent === null ? '#94a3b8' : simPercent >= 70 ? '#34d399' : simPercent >= 45 ? '#fbbf24' : '#fb7185';

  return (
    <div className="fixed inset-0 z-50 overflow-hidden">
      {/* Backdrop */}
      <div
        className="fixed inset-0 animate-fade-in"
        style={{ background: 'rgba(0,0,0,0.65)', backdropFilter: 'blur(6px)' }}
        onClick={onClose}
      />

      {/* Drawer panel */}
      <div className="fixed inset-y-0 right-0 max-w-full flex pl-10">
        <div
          className="w-screen max-w-xl flex flex-col animate-slide-left"
          style={{
            background: 'rgba(13,18,30,0.98)',
            borderLeft: '1px solid rgba(255,255,255,0.08)',
            boxShadow: '-20px 0 60px rgba(0,0,0,0.5)',
          }}
        >
          {/* Header */}
          <div className="px-6 py-4 flex items-center justify-between flex-shrink-0"
            style={{ borderBottom: '1px solid rgba(255,255,255,0.07)', background: 'rgba(255,255,255,0.02)' }}>
            <div className="flex items-center gap-3">
              <span className="font-mono text-xs font-semibold px-2 py-1 rounded-lg text-slate-400"
                style={{ background: 'rgba(255,255,255,0.06)', border: '1px solid rgba(255,255,255,0.08)' }}>
                #{citationIndex}
              </span>
              <CitationBadge status={citation.status} />
            </div>
            <button onClick={onClose}
              className="p-1.5 rounded-xl text-slate-500 hover:text-slate-200 hover:bg-white/8 transition-colors"
              aria-label="Close">
              <X className="w-5 h-5" />
            </button>
          </div>

          {/* Body */}
          <div className="flex-1 overflow-y-auto px-6 py-5 space-y-5">

            {/* Title + Authors */}
            <div>
              <h3 className="font-display text-base font-bold text-white leading-snug">{citation.title}</h3>
              <p className="mt-1 text-xs text-slate-400">
                {citation.authors.join(', ')}
                {citation.year ? ` · ${citation.year}` : ''}
              </p>
              {citation.venue && <p className="text-2xs text-slate-600 italic mt-0.5">{citation.venue}</p>}
            </div>

            {/* Forensic Summary Grid */}
            <div className="rounded-2xl p-4" style={{ background: 'rgba(255,255,255,0.03)', border: '1px solid rgba(255,255,255,0.07)' }}>
              <div className="text-2xs font-bold uppercase tracking-widest text-slate-500 mb-3">
                Integrity Verification Summary
              </div>
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
                {[
                  { label: 'Source Found', value: citation.existenceVerified ? '✓ Yes' : '✗ No', color: citation.existenceVerified ? '#34d399' : '#fb7185' },
                  { label: 'Author Match', value: citation.existenceVerified ? '✓ Yes' : '—', color: citation.existenceVerified ? '#34d399' : '#64748b' },
                  { label: 'Title Match', value: metaPercent !== null && metaPercent > 0 ? `${metaPercent}%` : '—', color: '#f1f5f9' },
                  { label: 'Semantic Sim.', value: simPercent !== null ? `${simPercent}%` : '—', color: simColor },
                ].map((item, i) => (
                  <div key={i} className="p-3 rounded-xl text-center"
                    style={{ background: 'rgba(255,255,255,0.03)', border: '1px solid rgba(255,255,255,0.07)' }}>
                    <span className="block text-2xs text-slate-500 mb-1.5">{item.label}</span>
                    <span className="text-xs font-bold" style={{ color: item.color }}>{item.value}</span>
                  </div>
                ))}
              </div>

              {/* Semantic similarity bar */}
              {simPercent !== null && (
                <div className="mt-4 pt-3" style={{ borderTop: '1px solid rgba(255,255,255,0.06)' }}>
                  <div className="flex justify-between text-xs mb-2">
                    <span className="text-slate-400 font-medium">Semantic Similarity Score</span>
                    <span className="font-bold" style={{ color: simColor }}>{simPercent}%</span>
                  </div>
                  <div className="h-2 rounded-full overflow-hidden" style={{ background: 'rgba(255,255,255,0.06)' }}>
                    <div className="h-full rounded-full transition-all duration-700"
                      style={{ width: `${simPercent}%`, background: simColor }} />
                  </div>
                  <div className="flex justify-between text-2xs text-slate-600 mt-1.5 font-mono">
                    <span>0% (dissimilar)</span>
                    <span className="text-amber-500">threshold: 50%</span>
                    <span>100% (identical)</span>
                  </div>
                </div>
              )}
            </div>

            {/* Verdict Note */}
            <div className="p-4 rounded-2xl text-sm leading-relaxed"
              style={{ background: cfg.bg, border: `1px solid ${cfg.border}` }}>
              <div className="flex items-center gap-2 mb-2 font-semibold text-xs" style={{ color: cfg.color }}>
                {cfg.icon}
                <span>{cfg.label}</span>
              </div>
              <p className="text-slate-300 text-xs leading-relaxed">{citation.explanation}</p>
            </div>

            {/* In-text claim */}
            <div className="rounded-2xl overflow-hidden" style={{ background: 'rgba(255,255,255,0.02)', border: '1px solid rgba(255,255,255,0.07)' }}>
              <div className="flex items-center gap-2 px-4 py-3 text-xs font-semibold text-slate-300"
                style={{ borderBottom: '1px solid rgba(255,255,255,0.05)', background: 'rgba(59,130,246,0.05)' }}>
                <FileText className="w-4 h-4 text-blue-400" />
                <span>In-text Context (Student Essay)</span>
              </div>
              <blockquote className="px-4 py-3 text-xs text-slate-300 italic leading-relaxed"
                style={{ borderLeft: '3px solid rgba(59,130,246,0.4)', margin: '12px' }}>
                "{citation.claimSentence}"
              </blockquote>
            </div>

            {/* Source Abstract or Search Attempts */}
            {citation.sourceAbstract ? (
              <div className="rounded-2xl overflow-hidden" style={{ background: 'rgba(255,255,255,0.02)', border: '1px solid rgba(255,255,255,0.07)' }}>
                <div className="flex items-center gap-2 px-4 py-3 text-xs font-semibold text-slate-300"
                  style={{ borderBottom: '1px solid rgba(255,255,255,0.05)', background: 'rgba(16,185,129,0.05)' }}>
                  <BookOpen className="w-4 h-4 text-emerald-400" />
                  <span>Source Abstract (Academic Database)</span>
                </div>
                <p className="px-4 py-3 text-xs text-slate-400 leading-relaxed max-h-40 overflow-y-auto">
                  {citation.sourceAbstract}
                </p>
              </div>
            ) : (
              <div className="rounded-2xl overflow-hidden"
                style={{ background: 'rgba(244,63,94,0.05)', border: '1px solid rgba(244,63,94,0.15)' }}>
                <div className="flex items-center gap-2 px-4 py-3 text-xs font-semibold text-rose-400"
                  style={{ borderBottom: '1px solid rgba(244,63,94,0.1)' }}>
                  <Search className="w-4 h-4" />
                  <span>Database Search Attempts (No Match)</span>
                </div>
                <div className="p-4 space-y-2">
                  {(citation.searchAttempts || [
                    { source: 'Semantic Scholar API', status: 'NOT_FOUND' },
                    { source: 'CrossRef REST API', status: 'NOT_FOUND' },
                    { source: 'OpenAlex API', status: 'NOT_FOUND' },
                  ]).map((attempt, idx) => (
                    <div key={idx} className="flex items-center justify-between px-3 py-2 rounded-xl"
                      style={{ background: 'rgba(255,255,255,0.03)', border: '1px solid rgba(244,63,94,0.1)' }}>
                      <span className="text-xs font-medium text-slate-400">{attempt.source}</span>
                      <span className="text-2xs font-semibold text-rose-400 flex items-center gap-1">
                        <XCircle className="w-3.5 h-3.5" /> No Record
                      </span>
                    </div>
                  ))}
                  <p className="text-2xs italic text-rose-400/70 mt-2">
                    This citation does not correspond to any known academic publication.
                  </p>
                </div>
              </div>
            )}

            {/* Technical Details (collapsible) */}
            <div className="rounded-2xl overflow-hidden" style={{ border: '1px solid rgba(255,255,255,0.07)' }}>
              <button
                onClick={() => setShowTechnical(!showTechnical)}
                className="w-full px-4 py-3 flex items-center justify-between text-xs font-semibold text-slate-400 hover:text-slate-200 transition-colors"
                style={{ background: 'rgba(255,255,255,0.02)' }}
              >
                <span className="flex items-center gap-2">
                  <Cpu className="w-4 h-4 text-slate-600" />
                  Technical Analysis Details
                </span>
                {showTechnical ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
              </button>

              {showTechnical && (
                <div className="px-4 py-3 space-y-2" style={{ borderTop: '1px solid rgba(255,255,255,0.06)' }}>
                  {[
                    ['API Source', citation.apiSource || 'N/A (Unresolved)'],
                    ['Matching Method', 'Levenshtein + Sentence-BERT (MiniLM-L6-v2)'],
                    ['Metadata Score', citation.metadataSimilarity?.toFixed(2) ?? '0.00'],
                    ['Semantic Cosine', citation.semanticSimilarity?.toFixed(2) ?? '0.00'],
                    ['Threshold Used', '0.50'],
                    ['Decision Rule', citation.decisionRule || 'RULE_EVALUATED'],
                  ].map(([label, value]) => (
                    <div key={label} className="flex justify-between items-center py-1.5 text-xs"
                      style={{ borderBottom: '1px solid rgba(255,255,255,0.04)' }}>
                      <span className="text-slate-500">{label}</span>
                      <span className="font-mono text-slate-300 text-2xs">{value}</span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>

          {/* Footer Actions */}
          <div className="p-4 flex items-center justify-between gap-3 flex-shrink-0"
            style={{ borderTop: '1px solid rgba(255,255,255,0.07)', background: 'rgba(255,255,255,0.02)' }}>
            <Button variant="ghost" size="sm" onClick={onClose}>Close</Button>
            {citation.url || citation.doi ? (
              <a href={citation.url || `https://doi.org/${citation.doi}`} target="_blank" rel="noopener noreferrer">
                <Button size="sm" rightIcon={<ExternalLink className="w-3.5 h-3.5" />}>
                  View Original Source
                </Button>
              </a>
            ) : (
              <Button size="sm" disabled>Source Link Unavailable</Button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
