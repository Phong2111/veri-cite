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
} from 'lucide-react';
import { Card } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { CitationTable } from '../components/citations/CitationTable';
import { CitationDetailDrawer } from '../components/citations/CitationDetailDrawer';
import { IntegrityRing } from '../components/analysis/IntegrityRing';
import { ProgressBar } from '../components/ui/ProgressBar';
import { api } from '../services/api';
import { AnalysisReport as IAnalysisReport, Citation } from '../types';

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
      api
        .getAnalysisReport(id)
        .then((data) => {
          setReport(data);
          setLoading(false);
        })
        .catch((err) => {
          console.error(err);
          setLoading(false);
        });
    }
  }, [id]);

  const handleOpenCitationDetail = (citation: Citation) => {
    const idx = report?.citations.findIndex((c) => c.id === citation.id) ?? -1;
    setSelectedCitation(citation);
    setSelectedCitationIndex(idx >= 0 ? idx + 1 : 1);
    setIsDrawerOpen(true);
  };

  const handleExportSummary = () => {
    window.print();
  };

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[400px] space-y-3">
        <div className="w-8 h-8 border-3 border-blue-600 border-t-transparent rounded-full animate-spin" />
        <p className="text-xs text-slate-500 font-medium">Loading analysis report...</p>
      </div>
    );
  }

  if (!report) {
    return (
      <div className="text-center py-12 space-y-3">
        <p className="text-sm font-semibold text-slate-800">Report not found</p>
        <Button size="sm" onClick={() => navigate('/documents')}>
          Back to Documents
        </Button>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Top Breadcrumb & Actions Bar */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="space-y-1">
          <Link
            to="/documents"
            className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-500 hover:text-slate-800 transition-colors"
          >
            <ArrowLeft className="w-3.5 h-3.5" />
            <span>Back to Documents</span>
          </Link>

          <div className="flex items-center gap-3 pt-1">
            <h1 className="text-2xl font-bold tracking-tight text-slate-900">
              {report.filename}
            </h1>
            <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200">
              <CheckCircle2 className="w-3.5 h-3.5" /> Analysis completed
            </span>
          </div>

          <div className="flex items-center gap-4 text-xs text-slate-400">
            <span className="flex items-center gap-1">
              <Calendar className="w-3.5 h-3.5" /> Analyzed {report.uploadDate}
            </span>
            <span>•</span>
            <span className="flex items-center gap-1">
              <Layers className="w-3.5 h-3.5" /> Neuro-Symbolic Verification Engine v1.0
            </span>
          </div>
        </div>

        {/* Quick Report Actions */}
        <div className="flex items-center gap-2 self-start sm:self-auto">
          <Button
            variant="outline"
            size="sm"
            onClick={handleExportSummary}
            leftIcon={<Download className="w-3.5 h-3.5" />}
          >
            Export PDF Report
          </Button>
        </div>
      </div>

      {/* OVERALL RESULT SUMMARY CARD */}
      <section aria-labelledby="overall-result-heading">
        <Card className="p-6 bg-gradient-to-br from-white to-slate-50/60 border border-slate-200/90 shadow-sm">
          <div className="flex flex-col md:flex-row items-stretch md:items-center justify-between gap-6">
            {/* Left: Radial Score and High-Level Verdict */}
            <div className="flex items-center gap-6">
              <IntegrityRing score={report.integrityScore} size={110} strokeWidth={9} />

              <div className="space-y-1.5">
                <span className="text-2xs font-bold uppercase tracking-wider text-slate-400">
                  Academic Integrity Rating
                </span>
                <h2 id="overall-result-heading" className="text-lg font-bold text-slate-900 leading-tight">
                  {report.integrityScore >= 80
                    ? 'High Citation Integrity'
                    : report.integrityScore >= 65
                    ? 'Moderate Citation Risk'
                    : 'Critical Citation Anomalies'}
                </h2>
                <p className="text-xs text-slate-500 max-w-md leading-relaxed">
                  {report.totalCitations} citations analyzed across academic databases. Identified{' '}
                  <strong className="text-slate-800">{report.verified} verified</strong>,{' '}
                  <strong className="text-amber-700">{report.suspicious} context mismatches</strong>, and{' '}
                  <strong className="text-rose-700">{report.hallucinated} fabricated sources</strong>.
                </p>
              </div>
            </div>

            {/* Right: Scannable Status Chips */}
            <div className="flex md:flex-col lg:flex-row items-center gap-2.5 sm:gap-3 shrink-0 pt-4 md:pt-0 border-t md:border-t-0 md:border-l border-slate-100 md:pl-6">
              <div className="flex-1 md:w-36 p-3 bg-emerald-50/80 border border-emerald-100 rounded-xl text-center">
                <div className="flex items-center justify-center gap-1.5 text-emerald-800 text-xs font-semibold">
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />
                  <span>Verified</span>
                </div>
                <span className="text-xl font-black text-emerald-800 block mt-0.5">
                  {report.verified}
                </span>
              </div>

              <div className="flex-1 md:w-36 p-3 bg-amber-50/80 border border-amber-100 rounded-xl text-center">
                <div className="flex items-center justify-center gap-1.5 text-amber-800 text-xs font-semibold">
                  <AlertTriangle className="w-3.5 h-3.5 text-amber-600" />
                  <span>Suspicious</span>
                </div>
                <span className="text-xl font-black text-amber-800 block mt-0.5">
                  {report.suspicious}
                </span>
              </div>

              <div className="flex-1 md:w-36 p-3 bg-rose-50/80 border border-rose-100 rounded-xl text-center">
                <div className="flex items-center justify-center gap-1.5 text-rose-800 text-xs font-semibold">
                  <XCircle className="w-3.5 h-3.5 text-rose-600" />
                  <span>Hallucinated</span>
                </div>
                <span className="text-xl font-black text-rose-800 block mt-0.5">
                  {report.hallucinated}
                </span>
              </div>
            </div>
          </div>

          {/* Mini Proportional Bar */}
          <div className="mt-5 pt-4 border-t border-slate-100">
            <ProgressBar
              value={0}
              size="sm"
              segments={[
                { value: report.verified, color: 'bg-emerald-500', label: 'Verified' },
                { value: report.suspicious, color: 'bg-amber-500', label: 'Suspicious' },
                { value: report.hallucinated, color: 'bg-rose-500', label: 'Hallucinated' },
              ]}
            />
          </div>
        </Card>
      </section>

      {/* DETECTED CITATIONS TABLE SECTION */}
      <section aria-labelledby="citations-table-heading">
        <div className="flex items-center justify-between mb-3">
          <div className="flex items-center gap-2">
            <h2 id="citations-table-heading" className="text-sm font-bold text-slate-800">
              Detected Citations
            </h2>
            <span className="text-2xs font-semibold text-slate-500 bg-slate-100 px-2 py-0.5 rounded-full">
              {report.citations.length} extracted
            </span>
          </div>

          <span className="text-2xs text-slate-400 hidden sm:inline">
            Click any row or "View" to open forensic verification details
          </span>
        </div>

        <CitationTable
          citations={report.citations}
          onSelectCitation={handleOpenCitationDetail}
          selectedCitationId={selectedCitation?.id}
        />
      </section>

      {/* RIGHT-SIDE CITATION DETAIL DRAWER (SLIDE-OVER PANEL) */}
      <CitationDetailDrawer
        citation={selectedCitation}
        citationIndex={selectedCitationIndex}
        isOpen={isDrawerOpen}
        onClose={() => setIsDrawerOpen(false)}
      />
    </div>
  );
};
