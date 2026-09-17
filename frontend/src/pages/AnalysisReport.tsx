import React, { useState, useEffect } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import {
  ArrowLeft,
  CheckCircle2,
  AlertTriangle,
  XCircle,
  Download,
  Calendar,
  Layers,
  Shield,
} from 'lucide-react';
import { Button } from '../components/ui/Button';
import { CitationTable } from '../components/citations/CitationTable';
import { CitationDetailDrawer } from '../components/citations/CitationDetailDrawer';
import { IntegrityRing } from '../components/analysis/IntegrityRing';
import { ProgressBar } from '../components/ui/ProgressBar';
import { api } from '../services/api';
import { AnalysisReport as IAnalysisReport, Citation } from '../types';

const getVerdictLabel = (score: number) => {
  if (score >= 80) return { text: 'High Citation Integrity', color: '#34d399' };
  if (score >= 65) return { text: 'Moderate Citation Risk', color: '#fbbf24' };
  return { text: 'Critical Citation Anomalies', color: '#fb7185' };
};

export const AnalysisReport: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [report, setReport] = useState<IAnalysisReport | null>(null);
  const [loading, setLoading] = useState(true);
  const [selectedCitation, setSelectedCitation] = useState<Citation | null>(null);
  const [selectedCitationIndex, setSelectedCitationIndex] = useState<number>(1);
  const [isDrawerOpen, setIsDrawerOpen] = useState(false);

  useEffect(() => {
    if (id) {
      setLoading(true);
      api.getAnalysisReport(id)
        .then((data) => { setReport(data); setLoading(false); })
        .catch((err) => { console.error(err); setLoading(false); });
    }
  }, [id]);

  const handleOpenCitationDetail = (citation: Citation) => {
    const idx = report?.citations.findIndex((c) => c.id === citation.id) ?? -1;
    setSelectedCitation(citation);
    setSelectedCitationIndex(idx >= 0 ? idx + 1 : 1);
    setIsDrawerOpen(true);
  };

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[500px] space-y-4">
        <div className="relative">
          <div className="w-12 h-12 rounded-full border-2 border-blue-500/20" />
          <div className="absolute inset-0 w-12 h-12 rounded-full border-2 border-transparent border-t-blue-500 animate-spin" />
        </div>
        <p className="text-sm text-slate-500 font-medium">Loading forensic report…</p>
      </div>
    );
  }

  if (!report) {
    return (
      <div className="text-center py-16 space-y-4">
        <div className="p-6 rounded-3xl inline-block" style={{ background: 'rgba(244,63,94,0.08)', border: '1px solid rgba(244,63,94,0.2)' }}>
          <Shield className="w-10 h-10 text-rose-500/60" />
        </div>
        <p className="text-base font-semibold text-slate-300">Report not found</p>
        <Button size="sm" variant="outline" onClick={() => navigate('/documents')}>
          Back to Documents
        </Button>
      </div>
    );
  }

  const verdict = getVerdictLabel(report.integrityScore);

  return (
    <div className="space-y-6">
      {/* Breadcrumb + Actions */}
      <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-4">
        <div className="space-y-2">
          <Link to="/documents"
            className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-500 hover:text-slate-200 transition-colors">
            <ArrowLeft className="w-3.5 h-3.5" />
            <span>Back to Documents</span>
          </Link>
          <div>
            <h1 className="font-display text-2xl font-bold text-white tracking-tight">{report.filename}</h1>
            <div className="flex items-center flex-wrap gap-4 mt-1.5 text-xs text-slate-500">
              <span className="flex items-center gap-1.5">
                <Calendar className="w-3.5 h-3.5" /> Analyzed {report.uploadDate}
              </span>
              <span className="flex items-center gap-1.5">
                <Layers className="w-3.5 h-3.5" /> Neuro-Symbolic Engine v1.0
              </span>
              <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold badge-verified">
                <CheckCircle2 className="w-3 h-3" /> Completed
              </span>
            </div>
          </div>
        </div>

        <Button variant="outline" size="sm" onClick={() => window.print()}
          leftIcon={<Download className="w-3.5 h-3.5" />}>
          Export PDF
        </Button>
      </div>

      {/* Summary Card */}
      <section>
        <div className="glass-elevated p-6">
          <div className="flex flex-col lg:flex-row items-stretch lg:items-center justify-between gap-6">
            {/* Integrity Ring + Verdict */}
            <div className="flex items-center gap-6">
              <IntegrityRing score={report.integrityScore} size={120} strokeWidth={10} />
              <div className="space-y-2">
                <span className="text-2xs font-bold uppercase tracking-widest text-slate-500">Academic Integrity Rating</span>
                <h2 className="font-display text-xl font-bold" style={{ color: verdict.color }}>
                  {verdict.text}
                </h2>
                <p className="text-sm text-slate-400 max-w-md leading-relaxed">
                  {report.totalCitations} citations analyzed across academic databases. Identified{' '}
                  <span className="text-emerald-400 font-semibold">{report.verified} verified</span>,{' '}
                  <span className="text-amber-400 font-semibold">{report.suspicious} suspicious</span>, and{' '}
                  <span className="text-rose-400 font-semibold">{report.hallucinated} fabricated</span> sources.
                </p>
              </div>
            </div>

            {/* Status chips */}
            <div className="flex lg:flex-col xl:flex-row items-center gap-3 flex-wrap lg:flex-shrink-0 pt-4 lg:pt-0"
              style={{ borderTop: '1px solid rgba(255,255,255,0.06)', paddingTop: '16px' }}>
              {[
                { icon: <CheckCircle2 className="w-4 h-4" />, label: 'Verified', value: report.verified, cls: 'badge-verified', color: '#34d399' },
                { icon: <AlertTriangle className="w-4 h-4" />, label: 'Suspicious', value: report.suspicious, cls: 'badge-suspicious', color: '#fbbf24' },
                { icon: <XCircle className="w-4 h-4" />, label: 'Hallucinated', value: report.hallucinated, cls: 'badge-hallucinated', color: '#fb7185' },
              ].map((s) => (
                <div key={s.label} className="rounded-2xl px-5 py-3 text-center flex-1 min-w-[80px]"
                  style={{ background: `rgba(${s.color === '#34d399' ? '16,185,129' : s.color === '#fbbf24' ? '245,158,11' : '244,63,94'},0.08)`, border: `1px solid rgba(${s.color === '#34d399' ? '16,185,129' : s.color === '#fbbf24' ? '245,158,11' : '244,63,94'},0.2)` }}>
                  <div className="flex items-center justify-center gap-1.5 mb-1 text-xs font-semibold" style={{ color: s.color }}>
                    {s.icon}
                    <span>{s.label}</span>
                  </div>
                  <span className="stat-number text-2xl" style={{ color: s.color }}>{s.value}</span>
                </div>
              ))}
            </div>
          </div>

          {/* Proportional bar */}
          <div className="mt-6 pt-5" style={{ borderTop: '1px solid rgba(255,255,255,0.06)' }}>
            <ProgressBar
              value={0}
              size="sm"
              showLabel
              segments={[
                { value: report.verified, color: 'bg-emerald-500', label: 'Verified' },
                { value: report.suspicious, color: 'bg-amber-500', label: 'Suspicious' },
                { value: report.hallucinated, color: 'bg-rose-500', label: 'Hallucinated' },
              ]}
            />
          </div>
        </div>
      </section>

      {/* Citations Table */}
      <section>
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center gap-3">
            <h2 className="text-sm font-display font-bold text-slate-200 uppercase tracking-wide">Detected Citations</h2>
            <span className="text-2xs px-2.5 py-1 rounded-full font-semibold text-slate-400"
              style={{ background: 'rgba(255,255,255,0.06)', border: '1px solid rgba(255,255,255,0.08)' }}>
              {report.citations.length} extracted
            </span>
          </div>
          <span className="text-2xs text-slate-600 hidden sm:inline">
            Click any row to view forensic details
          </span>
        </div>

        <CitationTable
          citations={report.citations}
          onSelectCitation={handleOpenCitationDetail}
          selectedCitationId={selectedCitation?.id}
        />
      </section>

      <CitationDetailDrawer
        citation={selectedCitation}
        citationIndex={selectedCitationIndex}
        isOpen={isDrawerOpen}
        onClose={() => setIsDrawerOpen(false)}
      />
    </div>
  );
};
