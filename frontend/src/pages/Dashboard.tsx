import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  CheckCircle2,
  AlertTriangle,
  XCircle,
  FileCheck2,
  ChevronRight,
  ArrowUpRight,
} from 'lucide-react';
import { FileUpload } from '../components/documents/FileUpload';
import { StatCard } from '../components/ui/StatCard';
import { Card } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { AnalysisProgressModal } from '../components/analysis/AnalysisProgressModal';
import { api } from '../services/api';
import { DocumentItem, AnalysisStepId } from '../types';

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

  // Compute aggregate statistics across analyzed essays
  const stats = React.useMemo(() => {
    const totalCitations = documents.reduce((acc, d) => acc + d.totalCitations, 0);
    const verified = documents.reduce((acc, d) => acc + d.verified, 0);
    const suspicious = documents.reduce((acc, d) => acc + d.suspicious, 0);
    const hallucinated = documents.reduce((acc, d) => acc + d.hallucinated, 0);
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

      // Brief delay before redirecting so user sees 100% completion
      setTimeout(() => {
        setIsAnalyzing(false);
        navigate(`/reports/${report.id}`);
      }, 600);
    } catch (err) {
      console.error(err);
      setIsAnalyzing(false);
      alert('Analysis failed. Please try again.');
    }
  };

  return (
    <div className="space-y-8">
      {/* Greeting Header */}
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-slate-900">
          Good morning, Phong
        </h1>
        <p className="mt-1 text-xs text-slate-500">
          Review citation integrity and hallucinated academic sources across your student essays.
        </p>
      </div>

      {/* Main Action: Upload Essay Card */}
      <section aria-labelledby="upload-heading">
        <div className="flex items-center justify-between mb-3">
          <h2 id="upload-heading" className="text-sm font-bold text-slate-800 flex items-center gap-2">
            <span>Upload Student Essay</span>
            <span className="text-2xs font-normal text-slate-400 bg-slate-100 px-2 py-0.5 rounded-full">
              PDF text-based
            </span>
          </h2>
        </div>
        <FileUpload onAnalyze={handleAnalyzeEssay} isLoading={isAnalyzing} />
      </section>

      {/* Summary Statistics Cards */}
      <section aria-labelledby="stats-heading">
        <h2 id="stats-heading" className="text-sm font-bold text-slate-800 mb-3">
          Citation Verification Overview
        </h2>
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <StatCard
            label="Citations Checked"
            value={stats.totalCitations || 32}
            sublabel="across 3 essays"
            variant="default"
            icon={<FileCheck2 className="w-4 h-4 text-blue-600" />}
          />
          <StatCard
            label="Verified"
            value={stats.verified || 27}
            sublabel="authentic & accurate"
            variant="verified"
            icon={<CheckCircle2 className="w-4 h-4 text-emerald-600" />}
          />
          <StatCard
            label="Suspicious"
            value={stats.suspicious || 4}
            sublabel="context mismatch"
            variant="suspicious"
            icon={<AlertTriangle className="w-4 h-4 text-amber-600" />}
          />
          <StatCard
            label="Hallucinated"
            value={stats.hallucinated || 1}
            sublabel="no matching source"
            variant="hallucinated"
            icon={<XCircle className="w-4 h-4 text-rose-600" />}
          />
        </div>
      </section>

      {/* Recent Analyses Compact Table */}
      <section aria-labelledby="recent-heading">
        <div className="flex items-center justify-between mb-3">
          <h2 id="recent-heading" className="text-sm font-bold text-slate-800">
            Recent Analyses
          </h2>
          <Button
            variant="ghost"
            size="sm"
            onClick={() => navigate('/documents')}
            rightIcon={<ArrowUpRight className="w-3.5 h-3.5" />}
          >
            All documents
          </Button>
        </div>

        <Card className="overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs border-collapse">
              <thead>
                <tr className="border-b border-slate-100 bg-slate-50/70 text-slate-500 uppercase tracking-wider font-semibold">
                  <th className="py-2.5 px-4">Document</th>
                  <th className="py-2.5 px-4">Analyzed</th>
                  <th className="py-2.5 px-4 text-center">Citations</th>
                  <th className="py-2.5 px-3 text-center text-emerald-700">Verified</th>
                  <th className="py-2.5 px-3 text-center text-amber-700">Suspicious</th>
                  <th className="py-2.5 px-3 text-center text-rose-700">Hallucinated</th>
                  <th className="py-2.5 px-4">Integrity</th>
                  <th className="py-2.5 px-4 text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {documents.map((doc) => (
                  <tr
                    key={doc.id}
                    onClick={() => navigate(`/reports/${doc.id}`)}
                    className="hover:bg-slate-50/80 cursor-pointer transition-colors"
                  >
                    <td className="py-3 px-4 font-semibold text-slate-800">
                      <div className="line-clamp-1">{doc.filename}</div>
                      <span className="text-2xs font-normal text-slate-400">
                        {doc.fileSize}
                      </span>
                    </td>

                    <td className="py-3 px-4 text-slate-500 whitespace-nowrap">
                      {doc.uploadDate}
                    </td>

                    <td className="py-3 px-4 text-center font-mono font-medium text-slate-700">
                      {doc.totalCitations}
                    </td>

                    <td className="py-3 px-3 text-center font-semibold text-emerald-700">
                      {doc.verified}
                    </td>

                    <td className="py-3 px-3 text-center font-semibold text-amber-700">
                      {doc.suspicious}
                    </td>

                    <td className="py-3 px-3 text-center font-semibold text-rose-700">
                      {doc.hallucinated}
                    </td>

                    <td className="py-3 px-4">
                      <div className="flex items-center gap-2">
                        <span
                          className={`font-bold ${
                            doc.integrityScore >= 80
                              ? 'text-emerald-700'
                              : doc.integrityScore >= 65
                              ? 'text-amber-700'
                              : 'text-rose-700'
                          }`}
                        >
                          {doc.integrityScore}%
                        </span>
                        <div className="w-16 h-1.5 rounded-full bg-slate-100 overflow-hidden">
                          <div
                            className={`h-full rounded-full ${
                              doc.integrityScore >= 80
                                ? 'bg-emerald-500'
                                : doc.integrityScore >= 65
                                ? 'bg-amber-500'
                                : 'bg-rose-500'
                            }`}
                            style={{ width: `${doc.integrityScore}%` }}
                          />
                        </div>
                      </div>
                    </td>

                    <td className="py-3 px-4 text-right">
                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          navigate(`/reports/${doc.id}`);
                        }}
                        className="inline-flex items-center gap-1 text-xs font-semibold text-blue-600 hover:text-blue-800"
                      >
                        <span>View report</span>
                        <ChevronRight className="w-3.5 h-3.5" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>
      </section>

      {/* Interactive 4-step progressive analysis simulation modal */}
      <AnalysisProgressModal
        isOpen={isAnalyzing}
        currentStep={analysisStep}
        progressPercent={analysisProgress}
        filename={activeFileName}
      />
    </div>
  );
};
