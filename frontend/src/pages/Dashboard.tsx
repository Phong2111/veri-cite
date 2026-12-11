import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { ChevronRight, AlertCircle } from 'lucide-react';
import { FileUpload } from '../components/documents/FileUpload';
import { Button } from '../components/ui/Button';
import { AnalysisProgressModal } from '../components/analysis/AnalysisProgressModal';
import { api } from '../services/api';
import { DocumentItem, AnalysisStepId, User } from '../types';
import { useLanguage } from '../contexts/LanguageContext';

const getIntegrityColor = (score: number) =>
  score >= 80 ? 'var(--status-verified)' : score >= 65 ? 'var(--status-suspicious)' : 'var(--status-hallucinated)';

export const Dashboard: React.FC = () => {
  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [currentUser, setCurrentUser] = useState<User | null>(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [analysisStep, setAnalysisStep] = useState<AnalysisStepId>('extract');
  const [analysisProgress, setAnalysisProgress] = useState(0);
  const [activeFileName, setActiveFileName] = useState('');
  const [uploadError, setUploadError] = useState<string | null>(null);
  const navigate = useNavigate();
  const { t } = useLanguage();

  const getGreeting = () => {
    const h = new Date().getHours();
    if (h < 12) return t('dash.greeting.morning');
    if (h < 18) return t('dash.greeting.afternoon');
    return t('dash.greeting.evening');
  };

  useEffect(() => {
    api.getDocuments().then(setDocuments).catch(() => {});
    // BUG-009 FIX: Fetch real user instead of using hardcoded mockCurrentUser
    api.getCurrentUser().then(setCurrentUser).catch(() => {});
    const onUserUpdated = (evt: Event) => {
      const detail = (evt as CustomEvent<User>).detail;
      if (detail) setCurrentUser(detail);
    };
    window.addEventListener('vericite:user-updated', onUserUpdated);
    return () => window.removeEventListener('vericite:user-updated', onUserUpdated);
  }, []);

  const handleAnalyzeEssay = async (file: File) => {
    setUploadError(null);
    setActiveFileName(file.name);
    setIsAnalyzing(true);
    setAnalysisProgress(10);
    try {
      const report = await api.uploadAndAnalyze(file, (step, progress) => {
        setAnalysisStep(step);
        setAnalysisProgress(progress);
      });
      setTimeout(() => { setIsAnalyzing(false); navigate(`/reports/${report.id}`); }, 600);
    } catch (err) {
      console.error(err);
      setIsAnalyzing(false);
      setUploadError(err instanceof Error && err.message ? err.message : t('dash.analysisFailed'));
    }
  };

  return (
    <div className="space-y-8">
      {/* ── Page header ── */}
      <div className="page-header flex flex-col sm:flex-row sm:items-end justify-between gap-4">
        <div>
          <p className="text-xs font-medium mb-0.5" style={{ color: 'var(--text-xmuted)' }}>
            {getGreeting()}
          </p>
          <h1 className="text-2xl font-semibold tracking-tight" style={{ color: 'var(--text-primary)' }}>
            {currentUser ? currentUser.name.split(' ')[0] : '...'}
          </h1>
          <p className="mt-1 text-sm leading-relaxed" style={{ color: 'var(--text-muted)' }}>
            {t('dash.subtitle')}
          </p>
        </div>
        <Button
          variant="secondary"
          size="sm"
          onClick={() => navigate('/documents')}
          rightIcon={<ChevronRight className="w-3.5 h-3.5" />}
        >
          {t('dash.allDocuments')}
        </Button>
      </div>

      {/* ── Upload section ── */}
      <section className="space-y-4">
        <div className="flex items-center gap-3">
          <h2 className="text-xs font-semibold uppercase tracking-widest" style={{ color: 'var(--text-muted)' }}>
            {t('dash.analyzeEssay')}
          </h2>
          <div className="flex-1 section-divider" />
          <span
            className="text-2xs px-2 py-0.5 rounded font-mono"
            style={{
              background: 'rgba(255,255,255,0.04)',
              border: '1px solid var(--border-subtle)',
              color: 'var(--text-xmuted)',
            }}
          >
            PDF
          </span>
        </div>
        <FileUpload onAnalyze={handleAnalyzeEssay} isLoading={isAnalyzing} />
        {uploadError && (
          <div
            className="flex items-center gap-2 px-3.5 py-2.5 rounded-lg text-xs"
            style={{
              background: 'rgba(239,68,68,0.07)',
              border: '1px solid rgba(239,68,68,0.18)',
              color: 'var(--status-hallucinated)',
            }}
          >
            <AlertCircle className="w-3.5 h-3.5 flex-shrink-0" />
            <span>{uploadError}</span>
          </div>
        )}
      </section>

      {/* ── Recent analyses ── */}
      <section className="space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <h2 className="text-xs font-semibold uppercase tracking-widest" style={{ color: 'var(--text-muted)' }}>
              {t('dash.recentAnalyses')}
            </h2>
            <div className="h-px w-12 section-divider" />
          </div>
          {documents.length > 0 && (
            <Button
              variant="ghost"
              size="xs"
              onClick={() => navigate('/documents')}
              rightIcon={<ChevronRight className="w-3.5 h-3.5" />}
            >
              {t('common.viewAll')}
            </Button>
          )}
        </div>

        {documents.length > 0 ? (
          <div
            className="rounded-xl overflow-hidden"
            style={{ border: '1px solid var(--border-subtle)' }}
          >
            <div className="overflow-x-auto">
              <table className="w-full text-xs border-collapse">
                <thead>
                  <tr style={{ borderBottom: '1px solid var(--border-subtle)', background: 'rgba(255,255,255,0.015)' }}>
                    {[
                      t('dash.col.document'),
                      t('dash.col.date'),
                      t('dash.col.citations'),
                      t('dash.col.verified'),
                      t('dash.col.flagged'),
                      t('dash.col.integrity'),
                      '',
                    ].map((h, i) => (
                      <th
                        key={i}
                        className={`py-2.5 px-4 font-medium text-2xs uppercase tracking-wider ${
                          i > 1 && i < 6 ? 'text-center' : i === 6 ? 'text-right' : 'text-left'
                        }`}
                        style={{ color: 'var(--text-xmuted)' }}
                      >
                        {h}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {documents.slice(0, 5).map((doc) => (
                    <tr
                      key={doc.id}
                      onClick={() => navigate(`/reports/${doc.id}`)}
                      className="table-row cursor-pointer group"
                    >
                      <td className="py-3 px-4">
                        <div className="font-medium truncate max-w-[180px] transition-colors group-hover:text-white" style={{ color: 'var(--text-secondary)' }}>
                          {doc.filename}
                        </div>
                        <span className="text-2xs" style={{ color: 'var(--text-xmuted)' }}>{doc.fileSize}</span>
                      </td>
                      <td className="py-3 px-4 whitespace-nowrap" style={{ color: 'var(--text-muted)' }}>
                        {doc.uploadDate}
                      </td>
                      <td className="py-3 px-4 text-center font-mono" style={{ color: 'var(--text-secondary)' }}>
                        {doc.totalCitations}
                      </td>
                      <td className="py-3 px-4 text-center font-mono font-semibold" style={{ color: 'var(--status-verified)' }}>
                        {doc.verified}
                      </td>
                      <td className="py-3 px-4 text-center font-mono font-semibold" style={{ color: 'var(--status-suspicious)' }}>
                        {doc.suspicious + doc.hallucinated}
                      </td>
                      <td className="py-3 px-4">
                        <div className="flex items-center gap-2">
                          <span className="font-mono font-semibold text-xs" style={{ color: getIntegrityColor(doc.integrityScore) }}>
                            {doc.integrityScore}%
                          </span>
                          <div className="w-12 h-1 rounded-full overflow-hidden" style={{ background: 'var(--border-subtle)' }}>
                            <div
                              className="h-full rounded-full"
                              style={{ width: `${doc.integrityScore}%`, background: getIntegrityColor(doc.integrityScore) }}
                            />
                          </div>
                        </div>
                      </td>
                      <td className="py-3 px-4 text-right">
                        <button
                          onClick={(e) => { e.stopPropagation(); navigate(`/reports/${doc.id}`); }}
                          className="inline-flex items-center gap-1 text-2xs font-medium transition-colors group-hover:text-white"
                          style={{ color: 'var(--text-muted)' }}
                        >
                          {t('common.report')}
                          <ChevronRight className="w-3 h-3" />
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        ) : (
          <div
            className="rounded-xl p-8 text-center"
            style={{
              border: '1px solid var(--border-subtle)',
              background: 'rgba(255,255,255,0.01)',
            }}
          >
            <p className="text-xs font-medium" style={{ color: 'var(--text-muted)' }}>
              {t('dash.emptyTitle')}
            </p>
            <p className="text-2xs mt-1" style={{ color: 'var(--text-xmuted)' }}>
              {t('dash.emptyDesc')}
            </p>
          </div>
        )}
      </section>

      <AnalysisProgressModal
        isOpen={isAnalyzing}
        currentStep={analysisStep}
        progressPercent={analysisProgress}
        filename={activeFileName}
      />
    </div>
  );
};
