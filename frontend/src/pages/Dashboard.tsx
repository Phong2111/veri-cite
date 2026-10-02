import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  CheckCircle2,
  AlertTriangle,
  XCircle,
  FileCheck2,
  ChevronRight,
} from 'lucide-react';
import { FileUpload } from '../components/documents/FileUpload';
import { StatCard } from '../components/ui/StatCard';
import { Button } from '../components/ui/Button';
import { AnalysisProgressModal } from '../components/analysis/AnalysisProgressModal';
import { api } from '../services/api';
import { DocumentItem, DocumentStats, AnalysisStepId, User } from '../types';

const getGreeting = () => {
  const h = new Date().getHours();
  if (h < 12) return 'Good morning';
  if (h < 18) return 'Good afternoon';
  return 'Good evening';
};

const getIntegrityColor = (score: number) =>
  score >= 80 ? 'var(--status-verified)' : score >= 65 ? 'var(--status-suspicious)' : 'var(--status-hallucinated)';

export const Dashboard: React.FC = () => {
  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [docStats, setDocStats] = useState<DocumentStats | null>(null);
  const [currentUser, setCurrentUser] = useState<User | null>(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [analysisStep, setAnalysisStep] = useState<AnalysisStepId>('extract');
  const [analysisProgress, setAnalysisProgress] = useState(0);
  const [activeFileName, setActiveFileName] = useState('');
  const navigate = useNavigate();

  useEffect(() => {
    api.getDocuments().then(setDocuments);
    // DEF-01 FIX: Fetch real aggregated statistics from SQLite backend
    api.getDocumentStats().then(setDocStats).catch(() => {});
    // BUG-009 FIX: Fetch real user instead of using hardcoded mockCurrentUser
    api.getCurrentUser().then(setCurrentUser).catch(() => {});
  }, []);

  const stats = React.useMemo(() => {
    if (docStats) {
      return {
        totalDocuments: docStats.totalDocuments ?? (docStats as any).total_documents ?? documents.length,
        totalCitations: docStats.totalCitations ?? (docStats as any).total_citations ?? 0,
        verified: docStats.verified ?? 0,
        suspicious: docStats.suspicious ?? 0,
        hallucinated: docStats.hallucinated ?? 0,
        avgIntegrityScore: docStats.avgIntegrityScore ?? (docStats as any).avg_integrity_score ?? 0,
      };
    }
    const totalCitations = documents.reduce((a, d) => a + d.totalCitations, 0);
    const verified = documents.reduce((a, d) => a + d.verified, 0);
    const suspicious = documents.reduce((a, d) => a + d.suspicious, 0);
    const hallucinated = documents.reduce((a, d) => a + d.hallucinated, 0);
    return {
      totalDocuments: documents.length,
      totalCitations,
      verified,
      suspicious,
      hallucinated,
    };
  }, [docStats, documents]);

  const handleAnalyzeEssay = async (file: File) => {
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
      alert('Analysis failed. Please try again.');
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
            Citation integrity checker for academic essays.
          </p>
        </div>
        <Button
          variant="secondary"
          size="sm"
          onClick={() => navigate('/documents')}
          rightIcon={<ChevronRight className="w-3.5 h-3.5" />}
        >
          All documents
        </Button>
      </div>

      {/* ── Upload section ── */}
      <section className="space-y-4">
        <div className="flex items-center gap-3">
          <h2 className="text-xs font-semibold uppercase tracking-widest" style={{ color: 'var(--text-muted)' }}>
            Analyze essay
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
      </section>

      {/* ── Stats ── */}
      <section className="space-y-4">
        <div className="flex items-center gap-3">
          <h2 className="text-xs font-semibold uppercase tracking-widest" style={{ color: 'var(--text-muted)' }}>
            Overview
          </h2>
          <div className="flex-1 section-divider" />
        </div>
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
          <StatCard
            label="Total Citations"
            value={stats.totalCitations}
            sublabel={`${stats.totalDocuments ?? documents.length} essays analyzed`}
            variant="default"
            icon={<FileCheck2 className="w-4 h-4" />}
          />
          <StatCard
            label="Verified"
            value={stats.verified}
            sublabel="authentic sources"
            variant="verified"
            icon={<CheckCircle2 className="w-4 h-4" />}
          />
          <StatCard
            label="Suspicious"
            value={stats.suspicious}
            sublabel="context mismatch"
            variant="suspicious"
            icon={<AlertTriangle className="w-4 h-4" />}
          />
          <StatCard
            label="Hallucinated"
            value={stats.hallucinated}
            sublabel="no source found"
            variant="hallucinated"
            icon={<XCircle className="w-4 h-4" />}
          />
        </div>
      </section>

      {/* ── Recent analyses ── */}
      <section className="space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <h2 className="text-xs font-semibold uppercase tracking-widest" style={{ color: 'var(--text-muted)' }}>
              Recent analyses
            </h2>
            <div className="h-px w-12 section-divider" />
          </div>
          <Button
            variant="ghost"
            size="xs"
            onClick={() => navigate('/documents')}
            rightIcon={<ChevronRight className="w-3.5 h-3.5" />}
          >
            View all
          </Button>
        </div>

        <div
          className="rounded-xl overflow-hidden"
          style={{ border: '1px solid var(--border-subtle)' }}
        >
          <div className="overflow-x-auto">
            <table className="w-full text-xs border-collapse">
              <thead>
                <tr style={{ borderBottom: '1px solid var(--border-subtle)', background: 'rgba(255,255,255,0.015)' }}>
                  {['Document', 'Date', 'Citations', 'Verified', 'Flagged', 'Integrity', ''].map((h, i) => (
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
                        Report
                        <ChevronRight className="w-3 h-3" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {documents.length === 0 && (
            <div className="py-14 text-center text-xs" style={{ color: 'var(--text-muted)' }}>
              No documents analyzed yet. Upload an essay above.
            </div>
          )}
        </div>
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
