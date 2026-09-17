import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  CheckCircle2,
  AlertTriangle,
  XCircle,
  FileCheck2,
  ArrowUpRight,
  ChevronRight,
  TrendingUp,
} from 'lucide-react';
import { FileUpload } from '../components/documents/FileUpload';
import { StatCard } from '../components/ui/StatCard';
import { Button } from '../components/ui/Button';
import { AnalysisProgressModal } from '../components/analysis/AnalysisProgressModal';
import { api } from '../services/api';
import { DocumentItem, AnalysisStepId } from '../types';
import { mockCurrentUser } from '../mocks/mockData';

const getGreeting = () => {
  const h = new Date().getHours();
  if (h < 12) return 'Good morning';
  if (h < 18) return 'Good afternoon';
  return 'Good evening';
};

const getIntegrityColor = (score: number) =>
  score >= 80 ? '#34d399' : score >= 65 ? '#fbbf24' : '#fb7185';

export const Dashboard: React.FC = () => {
  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [analysisStep, setAnalysisStep] = useState<AnalysisStepId>('extract');
  const [analysisProgress, setAnalysisProgress] = useState(0);
  const [activeFileName, setActiveFileName] = useState('');
  const navigate = useNavigate();

  useEffect(() => {
    api.getDocuments().then(setDocuments);
  }, []);

  const stats = React.useMemo(() => {
    const totalCitations = documents.reduce((a, d) => a + d.totalCitations, 0);
    const verified = documents.reduce((a, d) => a + d.verified, 0);
    const suspicious = documents.reduce((a, d) => a + d.suspicious, 0);
    const hallucinated = documents.reduce((a, d) => a + d.hallucinated, 0);
    return { totalCitations, verified, suspicious, hallucinated };
  }, [documents]);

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
      {/* Hero Header */}
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
        <div>
          <p className="text-xs font-semibold uppercase tracking-widest mb-1" style={{ color: 'rgba(99,102,241,0.8)' }}>
            {getGreeting()}
          </p>
          <h1 className="font-display text-3xl font-bold text-white tracking-tight">
            {mockCurrentUser.name.split(' ')[0]} 👋
          </h1>
          <p className="mt-1.5 text-sm text-slate-500 max-w-lg">
            Citation integrity checker for academic essays — detect hallucinated and misattributed sources instantly.
          </p>
        </div>
        <Button variant="outline" size="sm" onClick={() => navigate('/documents')}
          rightIcon={<TrendingUp className="w-3.5 h-3.5" />}>
          View all documents
        </Button>
      </div>

      {/* Upload Section */}
      <section>
        <div className="flex items-center gap-3 mb-4">
          <h2 className="text-sm font-display font-bold text-slate-200 uppercase tracking-wide">Analyze New Essay</h2>
          <div className="flex-1 h-px" style={{ background: 'rgba(255,255,255,0.06)' }} />
          <span className="text-2xs px-2.5 py-1 rounded-full font-medium text-blue-400"
            style={{ background: 'rgba(59,130,246,0.1)', border: '1px solid rgba(59,130,246,0.2)' }}>
            PDF text-based
          </span>
        </div>
        <FileUpload onAnalyze={handleAnalyzeEssay} isLoading={isAnalyzing} />
      </section>

      {/* Stats Overview */}
      <section>
        <div className="flex items-center gap-3 mb-4">
          <h2 className="text-sm font-display font-bold text-slate-200 uppercase tracking-wide">
            Citation Overview
          </h2>
          <div className="flex-1 h-px" style={{ background: 'rgba(255,255,255,0.06)' }} />
        </div>
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <StatCard
            label="Total Checked"
            value={stats.totalCitations || 32}
            sublabel={`across ${documents.length || 3} essays`}
            variant="default"
            icon={<FileCheck2 className="w-4 h-4" />}
          />
          <StatCard
            label="Verified"
            value={stats.verified || 27}
            sublabel="authentic & accurate"
            variant="verified"
            icon={<CheckCircle2 className="w-4 h-4" />}
          />
          <StatCard
            label="Suspicious"
            value={stats.suspicious || 4}
            sublabel="context mismatch"
            variant="suspicious"
            icon={<AlertTriangle className="w-4 h-4" />}
          />
          <StatCard
            label="Hallucinated"
            value={stats.hallucinated || 1}
            sublabel="no matching source"
            variant="hallucinated"
            icon={<XCircle className="w-4 h-4" />}
          />
        </div>
      </section>

      {/* Recent Analyses */}
      <section>
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center gap-3">
            <h2 className="text-sm font-display font-bold text-slate-200 uppercase tracking-wide">Recent Analyses</h2>
            <div className="h-px w-16" style={{ background: 'rgba(255,255,255,0.06)' }} />
          </div>
          <Button variant="ghost" size="xs" onClick={() => navigate('/documents')}
            rightIcon={<ArrowUpRight className="w-3.5 h-3.5" />}>
            View all
          </Button>
        </div>

        <div className="glass rounded-2xl overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-xs border-collapse">
              <thead>
                <tr style={{ borderBottom: '1px solid rgba(255,255,255,0.06)' }}>
                  {['Document', 'Analyzed', 'Citations', 'Verified', 'Suspicious', 'Hallucinated', 'Integrity', ''].map((h, i) => (
                    <th key={i} className={`py-3 px-4 text-2xs font-semibold uppercase tracking-wider text-slate-500 ${i > 2 && i < 7 ? 'text-center' : i === 7 ? 'text-right' : 'text-left'}`}>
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
                    className="table-row-dark cursor-pointer group"
                  >
                    <td className="py-3.5 px-4">
                      <div className="font-semibold text-slate-200 truncate max-w-[200px] group-hover:text-blue-400 transition-colors">
                        {doc.filename}
                      </div>
                      <span className="text-2xs text-slate-600">{doc.fileSize}</span>
                    </td>
                    <td className="py-3.5 px-4 text-slate-500 whitespace-nowrap">{doc.uploadDate}</td>
                    <td className="py-3.5 px-4 text-center font-mono font-semibold text-slate-300">{doc.totalCitations}</td>
                    <td className="py-3.5 px-4 text-center font-bold text-emerald-400">{doc.verified}</td>
                    <td className="py-3.5 px-4 text-center font-bold text-amber-400">{doc.suspicious}</td>
                    <td className="py-3.5 px-4 text-center font-bold text-rose-400">{doc.hallucinated}</td>
                    <td className="py-3.5 px-4">
                      <div className="flex items-center gap-2.5">
                        <span className="font-bold font-mono text-sm" style={{ color: getIntegrityColor(doc.integrityScore) }}>
                          {doc.integrityScore}%
                        </span>
                        <div className="w-14 h-1.5 rounded-full overflow-hidden" style={{ background: 'rgba(255,255,255,0.06)' }}>
                          <div
                            className="h-full rounded-full transition-all"
                            style={{ width: `${doc.integrityScore}%`, background: getIntegrityColor(doc.integrityScore) }}
                          />
                        </div>
                      </div>
                    </td>
                    <td className="py-3.5 px-4 text-right">
                      <button
                        onClick={(e) => { e.stopPropagation(); navigate(`/reports/${doc.id}`); }}
                        className="inline-flex items-center gap-1 text-xs font-semibold text-slate-500 hover:text-blue-400 transition-colors group-hover:text-blue-400"
                      >
                        <span>Report</span>
                        <ChevronRight className="w-3.5 h-3.5" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {documents.length === 0 && (
            <div className="py-16 text-center text-slate-600 text-sm">
              No documents analyzed yet. Upload your first essay above.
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
