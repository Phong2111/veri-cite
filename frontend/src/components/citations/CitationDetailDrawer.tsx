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
  const [showTechnicalDetails, setShowTechnicalDetails] = useState(false);

  if (!isOpen || !citation) return null;

  const simPercent =
    citation.semanticSimilarity !== undefined
      ? Math.round(citation.semanticSimilarity * 100)
      : null;

  const metaPercent =
    citation.metadataSimilarity !== undefined
      ? Math.round(citation.metadataSimilarity * 100)
      : null;

  return (
    <div className="fixed inset-0 z-50 overflow-hidden">
      {/* Backdrop */}
      <div
        className="fixed inset-0 bg-slate-900/40 backdrop-blur-xs transition-opacity duration-200"
        onClick={onClose}
      />

      <div className="fixed inset-y-0 right-0 max-w-full flex pl-10">
        <div className="w-screen max-w-xl bg-white shadow-2xl flex flex-col border-l border-slate-200 animate-slide-left">
          {/* Drawer Header */}
          <div className="px-6 py-4 border-b border-slate-100 flex items-center justify-between bg-slate-50/50">
            <div className="flex items-center gap-3">
              <span className="font-mono text-xs font-semibold text-slate-400 bg-slate-100 px-2 py-1 rounded">
                Citation #{citationIndex}
              </span>
              <CitationBadge status={citation.status} />
            </div>

            <button
              onClick={onClose}
              className="p-1 rounded-lg text-slate-400 hover:bg-slate-200/60 hover:text-slate-700 transition-colors"
              aria-label="Close panel"
            >
              <X className="w-5 h-5" />
            </button>
          </div>

          {/* Drawer Body */}
          <div className="flex-1 overflow-y-auto px-6 py-5 space-y-6">
            {/* Title & Citation Info */}
            <div>
              <h3 className="text-base font-bold text-slate-900 leading-snug">
                {citation.title}
              </h3>
              <p className="mt-1 text-xs text-slate-500">
                {citation.authors.join(', ')}
                {citation.year ? ` • ${citation.year}` : ''}
              </p>
              {citation.venue && (
                <p className="text-2xs text-slate-400 italic mt-0.5">
                  {citation.venue}
                </p>
              )}
            </div>

            {/* Quick Forensic Breakdown Grid */}
            <div className="bg-slate-50 rounded-xl p-4 border border-slate-100">
              <div className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-3">
                Integrity Verification Summary
              </div>

              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-center">
                <div className="p-2.5 bg-white rounded-lg border border-slate-100 shadow-2xs">
                  <span className="block text-2xs text-slate-400 mb-1">Source Found</span>
                  {citation.existenceVerified ? (
                    <span className="inline-flex items-center gap-1 text-xs font-bold text-emerald-700">
                      <CheckCircle2 className="w-3.5 h-3.5" /> Yes
                    </span>
                  ) : (
                    <span className="inline-flex items-center gap-1 text-xs font-bold text-rose-700">
                      <XCircle className="w-3.5 h-3.5" /> No
                    </span>
                  )}
                </div>

                <div className="p-2.5 bg-white rounded-lg border border-slate-100 shadow-2xs">
                  <span className="block text-2xs text-slate-400 mb-1">Author Match</span>
                  {citation.existenceVerified ? (
                    <span className="inline-flex items-center gap-1 text-xs font-bold text-emerald-700">
                      <CheckCircle2 className="w-3.5 h-3.5" /> Yes
                    </span>
                  ) : (
                    <span className="text-xs font-bold text-slate-400">—</span>
                  )}
                </div>

                <div className="p-2.5 bg-white rounded-lg border border-slate-100 shadow-2xs">
                  <span className="block text-2xs text-slate-400 mb-1">Title Match</span>
                  <span className="text-xs font-bold text-slate-800">
                    {metaPercent !== null && metaPercent > 0 ? `${metaPercent}%` : '—'}
                  </span>
                </div>

                <div className="p-2.5 bg-white rounded-lg border border-slate-100 shadow-2xs">
                  <span className="block text-2xs text-slate-400 mb-1">Semantic Sim.</span>
                  <span
                    className={`text-xs font-bold ${
                      simPercent === null
                        ? 'text-slate-400'
                        : simPercent >= 70
                        ? 'text-emerald-700'
                        : simPercent >= 45
                        ? 'text-amber-700'
                        : 'text-rose-700'
                    }`}
                  >
                    {simPercent !== null ? `${simPercent}%` : '—'}
                  </span>
                </div>
              </div>

              {/* Progress visual bar for Semantic Similarity */}
              {simPercent !== null && (
                <div className="mt-4 pt-3 border-t border-slate-200/60">
                  <div className="flex justify-between text-xs mb-1.5">
                    <span className="text-slate-500 font-medium">Semantic Similarity Score</span>
                    <span className="font-bold text-slate-800">{simPercent}%</span>
                  </div>
                  <div className="h-2 w-full rounded-full bg-slate-200 overflow-hidden">
                    <div
                      className={`h-full rounded-full transition-all duration-500 ${
                        simPercent >= 70
                          ? 'bg-emerald-500'
                          : simPercent >= 45
                          ? 'bg-amber-500'
                          : 'bg-rose-500'
                      }`}
                      style={{ width: `${simPercent}%` }}
                    />
                  </div>
                  <div className="flex justify-between text-2xs text-slate-400 mt-1 font-mono">
                    <span>0% (Dissimilar)</span>
                    <span className="text-amber-600 font-medium">Threshold: 50%</span>
                    <span>100% (Identical)</span>
                  </div>
                </div>
              )}
            </div>

            {/* Explanation Note */}
            <div
              className={`p-3.5 rounded-xl border text-xs leading-relaxed ${
                citation.status === 'VERIFIED'
                  ? 'bg-emerald-50/70 border-emerald-200/80 text-emerald-900'
                  : citation.status === 'SUSPICIOUS'
                  ? 'bg-amber-50/70 border-amber-200/80 text-amber-900'
                  : 'bg-rose-50/70 border-rose-200/80 text-rose-900'
              }`}
            >
              <div className="font-semibold mb-1 flex items-center gap-1.5">
                {citation.status === 'VERIFIED' && (
                  <CheckCircle2 className="w-4 h-4 text-emerald-600" />
                )}
                {citation.status === 'SUSPICIOUS' && (
                  <AlertTriangle className="w-4 h-4 text-amber-600" />
                )}
                {citation.status === 'HALLUCINATED' && (
                  <XCircle className="w-4 h-4 text-rose-600" />
                )}
                <span>
                  {citation.status === 'VERIFIED'
                    ? 'Verified Source & Context'
                    : citation.status === 'SUSPICIOUS'
                    ? 'Possible Context Mismatch'
                    : 'Fabricated Citation Detected'}
                </span>
              </div>
              <p>{citation.explanation}</p>
            </div>

            {/* In-Text Claim Context vs Source Abstract */}
            <div className="space-y-4">
              {/* Claim Sentence in Essay */}
              <div className="border border-slate-200 rounded-xl p-4 bg-white shadow-2xs">
                <div className="flex items-center gap-1.5 text-xs font-semibold text-slate-700 mb-2">
                  <FileText className="w-4 h-4 text-blue-600" />
                  <span>In-text Context (from Student Essay)</span>
                </div>
                <blockquote className="text-xs text-slate-700 italic border-l-2 border-blue-400 pl-3 py-1 bg-slate-50/60 rounded-r">
                  "{citation.claimSentence}"
                </blockquote>
              </div>

              {/* Source Abstract or Database Query Attempts */}
              {citation.sourceAbstract ? (
                <div className="border border-slate-200 rounded-xl p-4 bg-white shadow-2xs">
                  <div className="flex items-center gap-1.5 text-xs font-semibold text-slate-700 mb-2">
                    <BookOpen className="w-4 h-4 text-emerald-600" />
                    <span>Referenced Source Abstract (from Academic Database)</span>
                  </div>
                  <p className="text-xs text-slate-600 leading-relaxed max-h-48 overflow-y-auto bg-slate-50/60 p-3 rounded-lg border border-slate-100">
                    {citation.sourceAbstract}
                  </p>
                </div>
              ) : (
                /* Hallucinated Search Attempts */
                <div className="border border-rose-200 rounded-xl p-4 bg-rose-50/40">
                  <div className="flex items-center gap-1.5 text-xs font-semibold text-rose-800 mb-2">
                    <Search className="w-4 h-4 text-rose-600" />
                    <span>Database Search Attempts (No Match Found)</span>
                  </div>
                  <div className="space-y-2 text-xs">
                    {(citation.searchAttempts || [
                      { source: 'Semantic Scholar API', status: 'NOT_FOUND' },
                      { source: 'CrossRef REST API', status: 'NOT_FOUND' },
                      { source: 'arXiv API', status: 'NOT_FOUND' },
                    ]).map((attempt, idx) => (
                      <div
                        key={idx}
                        className="flex items-center justify-between p-2 rounded bg-white border border-rose-100"
                      >
                        <span className="font-medium text-slate-700">{attempt.source}</span>
                        <span className="inline-flex items-center gap-1 text-2xs font-semibold text-rose-700">
                          <XCircle className="w-3.5 h-3.5" /> No Record
                        </span>
                      </div>
                    ))}
                  </div>
                  <p className="text-2xs text-rose-600 mt-2 italic">
                    Review recommended: This citation does not correspond to any known academic publication.
                  </p>
                </div>
              )}
            </div>

            {/* Collapsible Technical Forensic Details */}
            <div className="border border-slate-200 rounded-xl overflow-hidden bg-white">
              <button
                onClick={() => setShowTechnicalDetails(!showTechnicalDetails)}
                className="w-full px-4 py-3 flex items-center justify-between text-xs font-semibold text-slate-700 hover:bg-slate-50 transition-colors"
              >
                <span className="flex items-center gap-2">
                  <Cpu className="w-4 h-4 text-slate-400" />
                  Technical Analysis Details
                </span>
                {showTechnicalDetails ? (
                  <ChevronUp className="w-4 h-4 text-slate-400" />
                ) : (
                  <ChevronDown className="w-4 h-4 text-slate-400" />
                )}
              </button>

              {showTechnicalDetails && (
                <div className="px-4 py-3 border-t border-slate-100 bg-slate-50/50 space-y-2.5 text-xs">
                  <div className="flex justify-between py-1 border-b border-slate-200/50">
                    <span className="text-slate-500">API Source</span>
                    <span className="font-mono text-slate-800 uppercase font-medium">
                      {citation.apiSource || 'N/A (Unresolved)'}
                    </span>
                  </div>
                  <div className="flex justify-between py-1 border-b border-slate-200/50">
                    <span className="text-slate-500">Matching Method</span>
                    <span className="text-slate-800 font-mono">
                      Levenshtein + Sentence-BERT (MiniLM-L6-v2)
                    </span>
                  </div>
                  <div className="flex justify-between py-1 border-b border-slate-200/50">
                    <span className="text-slate-500">Metadata Match Score</span>
                    <span className="text-slate-800 font-mono">
                      {citation.metadataSimilarity !== undefined
                        ? citation.metadataSimilarity.toFixed(2)
                        : '0.00'}
                    </span>
                  </div>
                  <div className="flex justify-between py-1 border-b border-slate-200/50">
                    <span className="text-slate-500">Semantic Cosine Score</span>
                    <span className="text-slate-800 font-mono">
                      {citation.semanticSimilarity !== undefined
                        ? citation.semanticSimilarity.toFixed(2)
                        : '0.00'}
                    </span>
                  </div>
                  <div className="flex justify-between py-1 border-b border-slate-200/50">
                    <span className="text-slate-500">Threshold Used</span>
                    <span className="text-slate-800 font-mono">0.50</span>
                  </div>
                  <div className="flex justify-between py-1">
                    <span className="text-slate-500">Decision Rule</span>
                    <span className="text-slate-800 font-mono text-2xs truncate max-w-xs">
                      {citation.decisionRule || 'RULE_EVALUATED'}
                    </span>
                  </div>
                </div>
              )}
            </div>
          </div>

          {/* Drawer Footer Actions */}
          <div className="p-4 border-t border-slate-100 bg-slate-50/80 flex items-center justify-between gap-3">
            <Button variant="outline" size="sm" onClick={onClose}>
              Close
            </Button>

            {citation.url || citation.doi ? (
              <a
                href={citation.url || `https://doi.org/${citation.doi}`}
                target="_blank"
                rel="noopener noreferrer"
              >
                <Button size="sm" rightIcon={<ExternalLink className="w-3.5 h-3.5" />}>
                  View Original Source
                </Button>
              </a>
            ) : (
              <Button size="sm" disabled>
                Source Link Unavailable
              </Button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
