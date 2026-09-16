import React, { useState, useEffect, useMemo } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Search,
  Plus,
  FileText,
} from 'lucide-react';
import { Button } from '../components/ui/Button';
import { Input } from '../components/ui/Input';
import { Card } from '../components/ui/Card';
import { Modal } from '../components/ui/Modal';
import { EmptyState } from '../components/ui/EmptyState';
import { FileUpload } from '../components/documents/FileUpload';
import { AnalysisProgressModal } from '../components/analysis/AnalysisProgressModal';
import { api } from '../services/api';
import { DocumentItem, DocumentStatus, AnalysisStepId } from '../types';

export const Documents: React.FC = () => {
  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState<'ALL' | DocumentStatus>('ALL');
  const [isUploadModalOpen, setIsUploadModalOpen] = useState(false);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [analysisStep, setAnalysisStep] = useState<AnalysisStepId>('extract');
  const [analysisProgress, setAnalysisProgress] = useState(0);
  const [activeFileName, setActiveFileName] = useState('');
  const navigate = useNavigate();

  useEffect(() => {
    api.getDocuments().then(setDocuments);
  }, []);

  const filteredDocs = useMemo(() => {
    return documents.filter((doc) => {
      if (statusFilter !== 'ALL' && doc.status !== statusFilter) return false;
      if (!searchQuery.trim()) return true;
      const q = searchQuery.toLowerCase();
      return doc.filename.toLowerCase().includes(q);
    });
  }, [documents, statusFilter, searchQuery]);

  const handleAnalyzeFromModal = async (file: File) => {
    setIsUploadModalOpen(false);
    setActiveFileName(file.name);
    setIsAnalyzing(true);
    setAnalysisProgress(15);

    try {
      const report = await api.uploadAndAnalyze(file, (step, progress) => {
        setAnalysisStep(step);
        setAnalysisProgress(progress);
      });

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
    <div className="space-y-6">
      {/* Header with Title and Upload Button */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">
            Documents
          </h1>
          <p className="mt-1 text-xs text-slate-500">
            Manage student essays and review citation verification status.
          </p>
        </div>

        <Button
          onClick={() => setIsUploadModalOpen(true)}
          leftIcon={<Plus className="w-4 h-4" />}
          size="md"
        >
          Upload Essay
        </Button>
      </div>

      {/* Controls: Search & Status Filters */}
      <div className="flex flex-col sm:flex-row gap-3 items-stretch sm:items-center justify-between">
        {/* Status Filter Tabs */}
        <div className="inline-flex rounded-lg bg-slate-100 p-0.5 self-start">
          <button
            onClick={() => setStatusFilter('ALL')}
            className={`px-3 py-1.5 text-xs font-medium rounded-md transition-colors ${
              statusFilter === 'ALL'
                ? 'bg-white text-slate-800 shadow-xs'
                : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            All ({documents.length})
          </button>
          <button
            onClick={() => setStatusFilter('COMPLETED')}
            className={`px-3 py-1.5 text-xs font-medium rounded-md transition-colors ${
              statusFilter === 'COMPLETED'
                ? 'bg-white text-emerald-700 shadow-xs'
                : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            Completed ({documents.filter((d) => d.status === 'COMPLETED').length})
          </button>
          <button
            onClick={() => setStatusFilter('PROCESSING')}
            className={`px-3 py-1.5 text-xs font-medium rounded-md transition-colors ${
              statusFilter === 'PROCESSING'
                ? 'bg-white text-blue-700 shadow-xs'
                : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            Processing (0)
          </button>
          <button
            onClick={() => setStatusFilter('FAILED')}
            className={`px-3 py-1.5 text-xs font-medium rounded-md transition-colors ${
              statusFilter === 'FAILED'
                ? 'bg-white text-rose-700 shadow-xs'
                : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            Failed (0)
          </button>
        </div>

        {/* Search */}
        <div className="w-full sm:w-72">
          <Input
            type="text"
            placeholder="Search documents..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            leftIcon={<Search className="w-3.5 h-3.5" />}
            className="py-1.5 text-xs"
          />
        </div>
      </div>

      {/* Document Cards Grid */}
      {filteredDocs.length === 0 ? (
        <EmptyState
          icon={<FileText className="w-8 h-8" />}
          title="No documents found"
          description="Upload your first student essay in PDF format to begin checking for hallucinated citations."
          actionLabel="Upload Essay"
          onAction={() => setIsUploadModalOpen(true)}
        />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {filteredDocs.map((doc) => (
            <Card
              key={doc.id}
              hoverable
              className="p-5 flex flex-col justify-between space-y-4"
            >
              <div>
                {/* Header */}
                <div className="flex items-start justify-between gap-3">
                  <div className="flex items-center gap-2.5 min-w-0">
                    <div className="p-2 bg-blue-50 text-blue-600 rounded-lg shrink-0">
                      <FileText className="w-4 h-4" />
                    </div>
                    <div className="min-w-0">
                      <h2
                        className="text-xs font-bold text-slate-900 truncate hover:text-blue-600 cursor-pointer"
                        title={doc.filename}
                        onClick={() => navigate(`/reports/${doc.id}`)}
                      >
                        {doc.filename}
                      </h2>
                      <span className="text-2xs text-slate-400">
                        {doc.uploadDate} • {doc.fileSize}
                      </span>
                    </div>
                  </div>

                  <span className="inline-flex items-center px-2 py-0.5 rounded text-2xs font-medium bg-emerald-50 text-emerald-700 border border-emerald-200">
                    Completed
                  </span>
                </div>

                {/* Metrics Breakdown */}
                <div className="mt-4 pt-3 border-t border-slate-100 space-y-2">
                  <div className="flex items-center justify-between text-xs">
                    <span className="text-slate-500 font-medium">Citations checked</span>
                    <span className="font-bold text-slate-800">{doc.totalCitations}</span>
                  </div>

                  {/* Badges row */}
                  <div className="grid grid-cols-3 gap-1.5 text-center text-2xs pt-1">
                    <div className="p-1.5 bg-emerald-50/80 rounded-md border border-emerald-100 text-emerald-800">
                      <span className="font-bold block text-xs">{doc.verified}</span>
                      <span>Verified</span>
                    </div>
                    <div className="p-1.5 bg-amber-50/80 rounded-md border border-amber-100 text-amber-800">
                      <span className="font-bold block text-xs">{doc.suspicious}</span>
                      <span>Suspicious</span>
                    </div>
                    <div className="p-1.5 bg-rose-50/80 rounded-md border border-rose-100 text-rose-800">
                      <span className="font-bold block text-xs">{doc.hallucinated}</span>
                      <span>Hallucinated</span>
                    </div>
                  </div>
                </div>
              </div>

              {/* Card Footer */}
              <div className="pt-3 border-t border-slate-100 flex items-center justify-between gap-2">
                <div className="text-xs">
                  <span className="text-slate-400 block text-2xs">Integrity Score</span>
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
                </div>

                <Button
                  size="sm"
                  variant="outline"
                  onClick={() => navigate(`/reports/${doc.id}`)}
                >
                  View Report
                </Button>
              </div>
            </Card>
          ))}
        </div>
      )}

      {/* Upload Essay Modal Dialog */}
      <Modal
        isOpen={isUploadModalOpen}
        onClose={() => setIsUploadModalOpen(false)}
        title="Upload Student Essay"
        description="Select a PDF essay with APA or IEEE formatted citations."
        maxWidth="lg"
      >
        <FileUpload onAnalyze={handleAnalyzeFromModal} />
      </Modal>

      {/* Progressive Analysis Simulation Stepper */}
      <AnalysisProgressModal
        isOpen={isAnalyzing}
        currentStep={analysisStep}
        progressPercent={analysisProgress}
        filename={activeFileName}
      />
    </div>
  );
};
