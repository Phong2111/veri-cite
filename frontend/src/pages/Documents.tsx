import React, { useState, useEffect, useMemo } from 'react';
import { useNavigate } from 'react-router-dom';
import { Search, Plus, FileText, CheckCircle2, AlertTriangle, XCircle, Grid3X3, List } from 'lucide-react';
import { Button } from '../components/ui/Button';
import { Input } from '../components/ui/Input';
import { Card } from '../components/ui/Card';
import { Modal } from '../components/ui/Modal';
import { EmptyState } from '../components/ui/EmptyState';
import { FileUpload } from '../components/documents/FileUpload';
import { AnalysisProgressModal } from '../components/analysis/AnalysisProgressModal';
import { IntegrityRing } from '../components/analysis/IntegrityRing';
import { api } from '../services/api';
import { DocumentItem, DocumentStatus, AnalysisStepId } from '../types';

const getIntegrityColor = (score: number) =>
  score >= 80 ? '#34d399' : score >= 65 ? '#fbbf24' : '#fb7185';

const getIntegrityLabel = (score: number) =>
  score >= 80 ? 'High Integrity' : score >= 65 ? 'Moderate Risk' : 'Critical';

type ViewMode = 'grid' | 'list';

export const Documents: React.FC = () => {
  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState<'ALL' | DocumentStatus>('ALL');
  const [viewMode, setViewMode] = useState<ViewMode>('grid');
  const [isUploadModalOpen, setIsUploadModalOpen] = useState(false);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [analysisStep, setAnalysisStep] = useState<AnalysisStepId>('extract');
  const [analysisProgress, setAnalysisProgress] = useState(0);
  const [activeFileName, setActiveFileName] = useState('');
  const navigate = useNavigate();

  useEffect(() => { api.getDocuments().then(setDocuments); }, []);

  const filteredDocs = useMemo(() => documents.filter((doc) => {
    if (statusFilter !== 'ALL' && doc.status !== statusFilter) return false;
    if (!searchQuery.trim()) return true;
    return doc.filename.toLowerCase().includes(searchQuery.toLowerCase());
  }), [documents, statusFilter, searchQuery]);

  const counts = useMemo(() => ({
    all: documents.length,
    completed: documents.filter((d) => d.status === 'COMPLETED').length,
    processing: documents.filter((d) => d.status === 'PROCESSING').length,
    failed: documents.filter((d) => d.status === 'FAILED').length,
  }), [documents]);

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
      setTimeout(() => { setIsAnalyzing(false); navigate(`/reports/${report.id}`); }, 600);
    } catch (err) {
      console.error(err);
      setIsAnalyzing(false);
      alert('Analysis failed. Please try again.');
    }
  };

  const filterTabs = [
    { key: 'ALL', label: `All`, count: counts.all, color: 'text-slate-300' },
    { key: 'COMPLETED', label: `Completed`, count: counts.completed, color: 'text-emerald-400' },
    { key: 'PROCESSING', label: `Processing`, count: counts.processing, color: 'text-blue-400' },
    { key: 'FAILED', label: `Failed`, count: counts.failed, color: 'text-rose-400' },
  ];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
        <div>
          <h1 className="font-display text-3xl font-bold text-white tracking-tight">Documents</h1>
          <p className="mt-1 text-sm text-slate-500">
            Manage student essays and review citation verification status.
          </p>
        </div>
        <Button onClick={() => setIsUploadModalOpen(true)} leftIcon={<Plus className="w-4 h-4" />}>
          Upload Essay
        </Button>
      </div>

      {/* Controls */}
      <div className="flex flex-col sm:flex-row gap-3 items-stretch sm:items-center justify-between">
        {/* Filter tabs */}
        <div className="flex gap-1 p-1 rounded-xl" style={{ background: 'rgba(255,255,255,0.04)', border: '1px solid rgba(255,255,255,0.07)' }}>
          {filterTabs.map((tab) => (
            <button
              key={tab.key}
              onClick={() => setStatusFilter(tab.key as any)}
              className={`px-3 py-1.5 text-xs font-semibold rounded-lg transition-all duration-150 whitespace-nowrap ${
                statusFilter === tab.key
                  ? `${tab.color} bg-white/8`
                  : 'text-slate-500 hover:text-slate-300'
              }`}
            >
              {tab.label} ({tab.count})
            </button>
          ))}
        </div>

        <div className="flex items-center gap-2">
          {/* Search */}
          <div className="w-full sm:w-60">
            <Input
              type="text"
              placeholder="Search documents..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              leftIcon={<Search className="w-3.5 h-3.5" />}
            />
          </div>
          {/* View toggle */}
          <div className="flex gap-1 p-1 rounded-xl flex-shrink-0"
            style={{ background: 'rgba(255,255,255,0.04)', border: '1px solid rgba(255,255,255,0.07)' }}>
            <button onClick={() => setViewMode('grid')} title="Grid view"
              className={`p-1.5 rounded-lg transition-colors ${viewMode === 'grid' ? 'text-white bg-white/10' : 'text-slate-500 hover:text-slate-300'}`}>
              <Grid3X3 className="w-4 h-4" />
            </button>
            <button onClick={() => setViewMode('list')} title="List view"
              className={`p-1.5 rounded-lg transition-colors ${viewMode === 'list' ? 'text-white bg-white/10' : 'text-slate-500 hover:text-slate-300'}`}>
              <List className="w-4 h-4" />
            </button>
          </div>
        </div>
      </div>

      {/* Document Grid/List */}
      {filteredDocs.length === 0 ? (
        <EmptyState
          icon={<FileText className="w-8 h-8" />}
          title="No documents found"
          description="Upload your first student essay in PDF format to begin checking for hallucinated citations."
          actionLabel="Upload Essay"
          onAction={() => setIsUploadModalOpen(true)}
        />
      ) : viewMode === 'grid' ? (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
          {filteredDocs.map((doc) => (
            <Card
              key={doc.id}
              hoverable
              glow="blue"
              className="flex flex-col justify-between space-y-4 !p-0 overflow-hidden"
              onClick={() => navigate(`/reports/${doc.id}`)}
            >
              {/* Card Top */}
              <div className="p-5">
                <div className="flex items-start justify-between gap-3 mb-4">
                  <div className="flex items-center gap-3 min-w-0">
                    <div className="p-2.5 rounded-xl flex-shrink-0"
                      style={{ background: 'rgba(59,130,246,0.1)', border: '1px solid rgba(59,130,246,0.2)' }}>
                      <FileText className="w-4 h-4 text-blue-400" />
                    </div>
                    <div className="min-w-0">
                      <h2 className="text-sm font-semibold text-slate-200 truncate">{doc.filename}</h2>
                      <span className="text-2xs text-slate-600">{doc.uploadDate} · {doc.fileSize}</span>
                    </div>
                  </div>
                  <span className="badge-verified text-2xs px-2 py-0.5 rounded-full font-semibold flex-shrink-0">
                    Completed
                  </span>
                </div>

                {/* Metrics */}
                <div className="grid grid-cols-3 gap-2 text-center">
                  {[
                    { icon: <CheckCircle2 className="w-3 h-3" />, label: 'Verified', value: doc.verified, color: '#34d399', bg: 'rgba(16,185,129,0.07)', border: 'rgba(16,185,129,0.15)' },
                    { icon: <AlertTriangle className="w-3 h-3" />, label: 'Suspicious', value: doc.suspicious, color: '#fbbf24', bg: 'rgba(245,158,11,0.07)', border: 'rgba(245,158,11,0.15)' },
                    { icon: <XCircle className="w-3 h-3" />, label: 'Hallucinated', value: doc.hallucinated, color: '#fb7185', bg: 'rgba(244,63,94,0.07)', border: 'rgba(244,63,94,0.15)' },
                  ].map((m, i) => (
                    <div key={i} className="p-2 rounded-xl"
                      style={{ background: m.bg, border: `1px solid ${m.border}` }}>
                      <div className="flex items-center justify-center gap-1 mb-0.5" style={{ color: m.color }}>
                        {m.icon}
                      </div>
                      <span className="stat-number text-base block" style={{ color: m.color }}>{m.value}</span>
                      <span className="text-2xs text-slate-600">{m.label}</span>
                    </div>
                  ))}
                </div>
              </div>

              {/* Card Footer */}
              <div className="px-5 pb-5" style={{ borderTop: '1px solid rgba(255,255,255,0.05)' }}>
                <div className="flex items-center justify-between pt-4">
                  <div className="flex items-center gap-3">
                    <IntegrityRing score={doc.integrityScore} size={50} strokeWidth={5} />
                    <div>
                      <p className="text-2xs text-slate-500">Integrity Score</p>
                      <p className="text-sm font-bold" style={{ color: getIntegrityColor(doc.integrityScore) }}>
                        {getIntegrityLabel(doc.integrityScore)}
                      </p>
                    </div>
                  </div>
                  <Button size="sm" variant="outline" onClick={(e) => { e.stopPropagation(); navigate(`/reports/${doc.id}`); }}>
                    View Report
                  </Button>
                </div>
              </div>
            </Card>
          ))}
        </div>
      ) : (
        /* List View */
        <div className="glass rounded-2xl overflow-hidden">
          {filteredDocs.map((doc, i) => (
            <div
              key={doc.id}
              onClick={() => navigate(`/reports/${doc.id}`)}
              className="flex items-center gap-4 px-5 py-4 cursor-pointer transition-all group hover:bg-white/3"
              style={{ borderBottom: i < filteredDocs.length - 1 ? '1px solid rgba(255,255,255,0.05)' : 'none' }}
            >
              <div className="p-2.5 rounded-xl flex-shrink-0"
                style={{ background: 'rgba(59,130,246,0.1)', border: '1px solid rgba(59,130,246,0.2)' }}>
                <FileText className="w-4 h-4 text-blue-400" />
              </div>
              <div className="flex-1 min-w-0">
                <p className="text-sm font-semibold text-slate-200 group-hover:text-blue-400 transition-colors truncate">{doc.filename}</p>
                <p className="text-2xs text-slate-600">{doc.uploadDate} · {doc.fileSize} · {doc.totalCitations} citations</p>
              </div>
              <div className="hidden sm:flex items-center gap-4 text-xs font-semibold">
                <span className="text-emerald-400">{doc.verified} verified</span>
                <span className="text-amber-400">{doc.suspicious} suspicious</span>
                <span className="text-rose-400">{doc.hallucinated} hallucinated</span>
              </div>
              <span className="text-sm font-bold ml-2" style={{ color: getIntegrityColor(doc.integrityScore) }}>
                {doc.integrityScore}%
              </span>
            </div>
          ))}
        </div>
      )}

      {/* Upload Modal */}
      <Modal isOpen={isUploadModalOpen} onClose={() => setIsUploadModalOpen(false)}
        title="Upload Student Essay" description="Select a PDF essay with APA or IEEE formatted citations." maxWidth="lg">
        <FileUpload onAnalyze={handleAnalyzeFromModal} />
      </Modal>

      <AnalysisProgressModal isOpen={isAnalyzing} currentStep={analysisStep}
        progressPercent={analysisProgress} filename={activeFileName} />
    </div>
  );
};
