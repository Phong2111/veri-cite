import React, { useState, useEffect, useRef } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import {
  ArrowLeft,
  CheckCircle2,
  AlertTriangle,
  XCircle,
  Download,
  Calendar,
  Cpu,
  Loader2,
  ChevronDown,
  FileText,
  ListFilter,
} from 'lucide-react';
import { Button } from '../components/ui/Button';
import { CitationTable } from '../components/citations/CitationTable';
import { CitationDetailDrawer } from '../components/citations/CitationDetailDrawer';
import { IntegrityRing } from '../components/analysis/IntegrityRing';
import { ProgressBar } from '../components/ui/ProgressBar';
import { api } from '../services/api';
import { AnalysisReport as IAnalysisReport, Citation } from '../types';
import { useLanguage } from '../contexts/LanguageContext';

export const AnalysisReport: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { lang, t } = useLanguage();
  const [report, setReport] = useState<IAnalysisReport | null>(null);
  const [loading, setLoading] = useState(true);
  const [selectedCitation, setSelectedCitation] = useState<Citation | null>(null);
  const [selectedCitationIndex, setSelectedCitationIndex] = useState<number>(1);
  const [isDrawerOpen, setIsDrawerOpen] = useState(false);
  const [isExporting, setIsExporting] = useState(false);
  const [isExportMenuOpen, setIsExportMenuOpen] = useState(false);
  const exportMenuRef = useRef<HTMLDivElement>(null);

  const getVerdictLabel = (score: number) => {
    if (score >= 80) return { text: t('report.verdict.high'), color: 'var(--status-verified)' };
    if (score >= 65) return { text: t('report.verdict.moderate'), color: 'var(--status-suspicious)' };
    return { text: t('report.verdict.critical'), color: 'var(--status-hallucinated)' };
  };

  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (exportMenuRef.current && !exportMenuRef.current.contains(e.target as Node)) {
        setIsExportMenuOpen(false);
      }
    };
    if (isExportMenuOpen) {
      document.addEventListener('mousedown', handleClickOutside);
    }
    return () => {
      document.removeEventListener('mousedown', handleClickOutside);
    };
  }, [isExportMenuOpen]);

  const handleExportPdf = async (mode: 'summary' | 'full' = 'summary') => {
    if (!report) return;
    try {
      setIsExporting(true);
      setIsExportMenuOpen(false);
      await api.exportReportPdf(report.id, report.filename, mode, lang);
    } catch (err) {
      console.error('Failed to export PDF, falling back to print:', err);
      window.print();
    } finally {
      setIsExporting(false);
    }
  };

  useEffect(() => {
    if (id) {
      let active = true;
      setLoading((prev) => (report ? prev : true));
      api.getAnalysisReport(id, lang)
        .then((data) => {
          if (!active) return;
          setReport(data);
          setSelectedCitation((prev) =>
            prev ? data.citations.find((c) => c.id === prev.id) ?? prev : null,
          );
          setLoading(false);
        })
        .catch((err) => {
          console.error(err);
          if (active) setLoading(false);
        });
      return () => { active = false; };
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id, lang]);

  const handleOpenCitationDetail = (citation: Citation) => {
    const idx = report?.citations.findIndex((c) => c.id === citation.id) ?? -1;
    setSelectedCitation(citation);
    setSelectedCitationIndex(idx >= 0 ? idx + 1 : 1);
    setIsDrawerOpen(true);
  };

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[400px] gap-3">
        <div className="relative w-10 h-10">
          <div className="absolute inset-0 rounded-full" style={{ border: '1px solid var(--border-subtle)' }} />
          <div className="absolute inset-0 rounded-full animate-spin-slow" style={{ border: '1px solid transparent', borderTop: '1px solid var(--text-muted)' }} />
        </div>
        <p className="text-xs" style={{ color: 'var(--text-muted)' }}>{t('report.loading')}</p>
      </div>
    );
  }

  if (!report) {
    return (
      <div className="text-center py-16 space-y-4">
        <p className="text-sm font-medium" style={{ color: 'var(--text-secondary)' }}>{t('report.notFound')}</p>
        <Button size="sm" variant="secondary" onClick={() => navigate('/documents')}>
          {t('report.backToDocs')}
        </Button>
      </div>
    );
  }

  const verdict = getVerdictLabel(report.integrityScore);

  return (
    <div className="space-y-7">
      {/* Breadcrumb + actions */}
      <div className="page-header flex flex-col sm:flex-row sm:items-start justify-between gap-4">
        <div className="space-y-2">
          <Link
            to="/documents"
            className="inline-flex items-center gap-1.5 text-xs font-medium transition-colors"
            style={{ color: 'var(--text-muted)' }}
            onMouseEnter={(e) => ((e.currentTarget as HTMLElement).style.color = 'var(--text-secondary)')}
            onMouseLeave={(e) => ((e.currentTarget as HTMLElement).style.color = 'var(--text-muted)')}
          >
            <ArrowLeft className="w-3.5 h-3.5" />
            {t('nav.documents')}
          </Link>
          <div>
            <h1 className="text-xl font-semibold tracking-tight" style={{ color: 'var(--text-primary)' }}>
              {report.filename}
            </h1>
            <div className="flex items-center flex-wrap gap-4 mt-1 text-xs" style={{ color: 'var(--text-muted)' }}>
              <span className="flex items-center gap-1.5">
                <Calendar className="w-3.5 h-3.5" /> {report.uploadDate}
              </span>
              <span className="flex items-center gap-1.5">
                <Cpu className="w-3.5 h-3.5" /> Neuro-Symbolic v1.0
              </span>
              <span className="badge badge-verified">
                <CheckCircle2 className="w-3 h-3" /> {t('docStatus.COMPLETED')}
              </span>
            </div>
          </div>
        </div>
        {/* Export PDF Split Dropdown Button */}
        <div className="relative inline-block" ref={exportMenuRef}>
          <div className="inline-flex items-center rounded-lg shadow-sm" style={{ border: '1px solid var(--border-subtle)' }}>
            <Button
              variant="secondary"
              size="sm"
              className="rounded-r-none border-r"
              style={{ borderRightColor: 'var(--border-subtle)' }}
              onClick={() => handleExportPdf('summary')}
              disabled={isExporting}
              leftIcon={
                isExporting ? (
                  <Loader2 className="w-3.5 h-3.5 animate-spin" />
                ) : (
                  <Download className="w-3.5 h-3.5" />
                )
              }
            >
              {isExporting ? t('report.exporting') : t('report.exportPdf')}
            </Button>
            <Button
              variant="secondary"
              size="sm"
              className="rounded-l-none px-2"
              onClick={() => setIsExportMenuOpen((prev) => !prev)}
              disabled={isExporting}
              title={t('report.exportOptions')}
              aria-label={t('report.exportOptions')}
            >
              <ChevronDown className="w-3.5 h-3.5" />
            </Button>
          </div>

          {isExportMenuOpen && (
            <div
              className="absolute right-0 mt-1.5 w-72 rounded-xl py-1.5 shadow-xl z-30"
              style={{
                background: 'var(--bg-card)',
                border: '1px solid var(--border-subtle)',
                backdropFilter: 'blur(16px)',
              }}
            >
              <div className="px-3 py-1.5 text-2xs font-semibold uppercase tracking-wider" style={{ color: 'var(--text-xmuted)' }}>
                {t('report.exportMenuTitle')}
              </div>
              <button
                type="button"
                className="w-full text-left px-3 py-2 text-xs flex items-start gap-2.5 transition-colors hover-row"
                onClick={() => handleExportPdf('summary')}
              >
                <FileText className="w-4 h-4 mt-0.5 flex-shrink-0 text-indigo-500" />
                <div>
                  <div className="font-semibold" style={{ color: 'var(--text-primary)' }}>
                    {t('report.exportSummaryTitle')} <span className="text-2xs font-semibold ml-1" style={{ color: 'var(--admin-accent-text)' }}>{t('report.exportSummaryDefault')}</span>
                  </div>
                  <p className="text-2xs mt-0.5" style={{ color: 'var(--text-muted)' }}>
                    {t('report.exportSummaryDesc')}
                  </p>
                </div>
              </button>
              <button
                type="button"
                className="w-full text-left px-3 py-2 text-xs flex items-start gap-2.5 transition-colors hover-row"
                onClick={() => handleExportPdf('full')}
              >
                <ListFilter className="w-4 h-4 mt-0.5 flex-shrink-0" style={{ color: 'var(--status-verified)' }} />
                <div>
                  <div className="font-semibold" style={{ color: 'var(--text-primary)' }}>
                    {t('report.exportFullTitle')}
                  </div>
                  <p className="text-2xs mt-0.5" style={{ color: 'var(--text-muted)' }}>
                    {t('report.exportFullDesc', { n: report.totalCitations })}
                  </p>
                </div>
              </button>
            </div>
          )}
        </div>
      </div>

      {/* Summary — structured grid, not big glass card */}
      <section>
        <div
          className="rounded-xl p-5"
          style={{ border: '1px solid var(--border-subtle)', background: 'var(--bg-card)' }}
        >
          <div className="flex flex-col lg:flex-row items-stretch lg:items-center justify-between gap-6">
            {/* Ring + verdict */}
            <div className="flex items-center gap-5">
              <IntegrityRing score={report.integrityScore} size={110} strokeWidth={9} />
              <div className="space-y-2">
                <p className="text-2xs font-medium uppercase tracking-widest" style={{ color: 'var(--text-xmuted)' }}>
                  {t('report.integrityRating')}
                </p>
                <h2 className="text-lg font-semibold" style={{ color: verdict.color }}>
                  {verdict.text}
                </h2>
                <p className="text-xs leading-relaxed max-w-sm" style={{ color: 'var(--text-muted)' }}>
                  {t('report.summaryLine', { total: report.totalCitations })}{' '}
                  <span style={{ color: 'var(--status-verified)' }}>{t('report.summaryVerified', { n: report.verified })}</span>,{' '}
                  <span style={{ color: 'var(--status-suspicious)' }}>{t('report.summarySuspicious', { n: report.suspicious })}</span>,{' '}
                  <span style={{ color: 'var(--status-hallucinated)' }}>{t('report.summaryFabricated', { n: report.hallucinated })}</span>.
                </p>
              </div>
            </div>

            {/* Status chips */}
            <div
              className="flex lg:flex-col xl:flex-row items-center gap-2 flex-wrap lg:flex-shrink-0 pt-4 lg:pt-0"
              style={{ borderTop: '1px solid var(--border-subtle)', paddingTop: '16px' }}
            >
              {[
                { icon: <CheckCircle2 className="w-3.5 h-3.5" />, label: t('status.VERIFIED'), value: report.verified, color: 'var(--status-verified)', bg: 'var(--status-verified-bg)', border: 'var(--status-verified-border)' },
                { icon: <AlertTriangle className="w-3.5 h-3.5" />, label: t('status.SUSPICIOUS'), value: report.suspicious, color: 'var(--status-suspicious)', bg: 'var(--status-suspicious-bg)', border: 'var(--status-suspicious-border)' },
                { icon: <XCircle className="w-3.5 h-3.5" />, label: t('status.HALLUCINATED'), value: report.hallucinated, color: 'var(--status-hallucinated)', bg: 'var(--status-hallucinated-bg)', border: 'var(--status-hallucinated-border)' },
              ].map((s) => (
                <div
                  key={s.label}
                  className="rounded-xl px-5 py-3 text-center flex-1 min-w-[80px]"
                  style={{ background: s.bg, border: `1px solid ${s.border}` }}
                >
                  <div className="flex items-center justify-center gap-1.5 mb-1 text-xs font-medium" style={{ color: s.color }}>
                    {s.icon}
                    <span>{s.label}</span>
                  </div>
                  <span className="stat-number text-2xl" style={{ color: s.color }}>{s.value}</span>
                </div>
              ))}
            </div>
          </div>

          {/* Proportional bar */}
          <div className="mt-5 pt-5" style={{ borderTop: '1px solid var(--border-subtle)' }}>
            <ProgressBar
              value={0}
              size="sm"
              showLabel
              segments={[
                { value: report.verified, color: 'bg-emerald-500', label: t('status.VERIFIED') },
                { value: report.suspicious, color: 'bg-amber-500', label: t('status.SUSPICIOUS') },
                { value: report.hallucinated, color: 'bg-rose-500', label: t('status.HALLUCINATED') },
              ]}
            />
          </div>
        </div>
      </section>

      {/* Citations table */}
      <section className="space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <h2 className="text-xs font-semibold uppercase tracking-widest" style={{ color: 'var(--text-muted)' }}>
              {t('report.detectedCitations')}
            </h2>
            <span
              className="text-2xs px-2 py-0.5 rounded font-mono"
              style={{
                background: 'rgba(255,255,255,0.04)',
                border: '1px solid var(--border-subtle)',
                color: 'var(--text-xmuted)',
              }}
            >
              {t('report.foundCount', { n: report.citations.length })}
            </span>
          </div>
          <span className="text-2xs hidden sm:inline" style={{ color: 'var(--text-xmuted)' }}>
            {t('report.clickRowHint')}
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
