import React, { useState, useEffect, useMemo } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Search,
  Plus,
  FileText,
  CheckCircle2,
  AlertTriangle,
  XCircle,
  Grid3X3,
  List,
  ChevronRight,
} from 'lucide-react';
import { Button } from '../components/ui/Button';
import { Input } from '../components/ui/Input';
import { Modal } from '../components/ui/Modal';
import { EmptyState } from '../components/ui/EmptyState';
import { FileUpload } from '../components/documents/FileUpload';
import { AnalysisProgressModal } from '../components/analysis/AnalysisProgressModal';
import { IntegrityRing } from '../components/analysis/IntegrityRing';
import { api } from '../services/api';
import { DocumentItem, DocumentStatus, AnalysisStepId } from '../types';
import { useLanguage } from '../contexts/LanguageContext';
import { docStatusLabel } from '../i18n';

const getIntegrityColor = (score: number) =>
  score >= 80 ? 'var(--status-verified)' : score >= 65 ? 'var(--status-suspicious)' : 'var(--status-hallucinated)';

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
  const [uploadError, setUploadError] = useState<string | null>(null);
  const navigate = useNavigate();
  const { lang, t } = useLanguage();

  const getIntegrityLabel = (score: number) =>
    score >= 80 ? t('docs.integrity.high') : score >= 65 ? t('docs.integrity.moderate') : t('docs.integrity.critical');

  useEffect(() => { api.getDocuments().then(setDocuments).catch(() => {}); }, []);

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
    setUploadError(null);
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
      setUploadError(err instanceof Error && err.message ? err.message : t('dash.analysisFailed'));
    }
  };

  const filterTabs = [
    { key: 'ALL', label: t('common.all'), count: counts.all },
    { key: 'COMPLETED', label: t('docStatus.COMPLETED'), count: counts.completed },
    { key: 'PROCESSING', label: t('docStatus.PROCESSING'), count: counts.processing },
    { key: 'FAILED', label: t('docStatus.FAILED'), count: counts.failed },
  ];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="page-header flex flex-col sm:flex-row sm:items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight" style={{ color: 'var(--text-primary)' }}>
            {t('docs.title')}
          </h1>
          <p className="mt-1 text-sm" style={{ color: 'var(--text-muted)' }}>
            {t('docs.subtitle')}
          </p>
        </div>
        <Button
          id="upload-essay-btn"
          onClick={() => { setUploadError(null); setIsUploadModalOpen(true); }}
          leftIcon={<Plus className="w-3.5 h-3.5" />}
          size="sm"
        >
          {t('docs.uploadBtn')}
        </Button>
      </div>

      {uploadError && (
        <div
          className="flex items-center justify-between gap-2 px-3.5 py-2.5 rounded-lg text-xs"
          style={{
            background: 'rgba(239,68,68,0.07)',
            border: '1px solid rgba(239,68,68,0.18)',
            color: 'var(--status-hallucinated)',
          }}
        >
          <span>{uploadError}</span>
          <button
            type="button"
            onClick={() => setUploadError(null)}
            className="underline text-2xs"
          >
            {t('common.dismiss')}
          </button>
        </div>
      )}

      {/* Controls */}
      <div className="flex flex-col sm:flex-row gap-3 items-stretch sm:items-center justify-between">
        {/* Filter tabs — underline style */}
        <div className="flex gap-0" style={{ borderBottom: '1px solid var(--border-subtle)' }}>
          {filterTabs.map((tab) => (
            <button
              key={tab.key}
              onClick={() => setStatusFilter(tab.key as 'ALL' | DocumentStatus)}
              className="px-4 py-2 text-xs font-medium transition-all relative whitespace-nowrap"
              style={{
                color: statusFilter === tab.key ? 'var(--text-primary)' : 'var(--text-muted)',
                borderBottom: statusFilter === tab.key ? '1px solid var(--text-primary)' : '1px solid transparent',
                marginBottom: '-1px',
              }}
            >
              {tab.label}
              <span
                className="ml-1.5 text-2xs font-mono"
                style={{ color: statusFilter === tab.key ? 'var(--text-secondary)' : 'var(--text-xmuted)' }}
              >
                {tab.count}
              </span>
            </button>
          ))}
        </div>

        <div className="flex items-center gap-2">
          <div className="w-52">
            <Input
              id="documents-search"
              type="text"
              placeholder={t('docs.searchPlaceholder')}
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              leftIcon={<Search className="w-3.5 h-3.5" />}
            />
          </div>
          {/* View toggle */}
          <div
            className="flex gap-0.5 p-1 rounded-lg flex-shrink-0"
            style={{ background: 'rgba(255,255,255,0.04)', border: '1px solid var(--border-subtle)' }}
          >
            <button
              id="view-grid-btn"
              onClick={() => setViewMode('grid')}
              title={t('docs.gridView')}
              className="p-1.5 rounded-md transition-colors"
              style={{
                background: viewMode === 'grid' ? 'rgba(255,255,255,0.08)' : 'transparent',
                color: viewMode === 'grid' ? 'var(--text-primary)' : 'var(--text-muted)',
              }}
            >
              <Grid3X3 className="w-3.5 h-3.5" />
            </button>
            <button
              id="view-list-btn"
              onClick={() => setViewMode('list')}
              title={t('docs.listView')}
              className="p-1.5 rounded-md transition-colors"
              style={{
                background: viewMode === 'list' ? 'rgba(255,255,255,0.08)' : 'transparent',
                color: viewMode === 'list' ? 'var(--text-primary)' : 'var(--text-muted)',
              }}
            >
              <List className="w-3.5 h-3.5" />
            </button>
          </div>
        </div>
      </div>

      {/* Document Grid/List */}
      {filteredDocs.length === 0 ? (
        <EmptyState
          icon={<FileText className="w-7 h-7" />}
          title={t('docs.emptyTitle')}
          description={t('docs.emptyDesc')}
          actionLabel={t('docs.uploadBtn')}
          onAction={() => setIsUploadModalOpen(true)}
        />
      ) : viewMode === 'grid' ? (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-3">
          {filteredDocs.map((doc) => (
            <div
              key={doc.id}
              className="card cursor-pointer flex flex-col gap-0 overflow-hidden"
              onClick={() => navigate(`/reports/${doc.id}`)}
            >
              {/* Card top */}
              <div className="p-4 flex flex-col gap-3">
                <div className="flex items-start justify-between gap-3">
                  <div className="flex items-center gap-2.5 min-w-0">
                    <div
                      className="p-2 rounded-lg flex-shrink-0"
                      style={{ background: 'rgba(255,255,255,0.04)', border: '1px solid var(--border-subtle)' }}
                    >
                      <FileText className="w-3.5 h-3.5" style={{ color: 'var(--text-muted)' }} />
                    </div>
                    <div className="min-w-0">
                      <h2 className="text-xs font-medium truncate" style={{ color: 'var(--text-primary)' }}>
                        {doc.filename}
                      </h2>
                      <span className="text-2xs" style={{ color: 'var(--text-xmuted)' }}>
                        {doc.uploadDate} · {doc.fileSize}
                      </span>
                    </div>
                  </div>
                  <span className="badge badge-verified flex-shrink-0">{docStatusLabel(lang, doc.status)}</span>
                </div>

                {/* Metrics */}
                <div className="grid grid-cols-3 gap-1.5 text-center">
                  {[
                    { icon: <CheckCircle2 className="w-3 h-3" />, label: t('status.VERIFIED'), value: doc.verified, color: 'var(--status-verified)' },
                    { icon: <AlertTriangle className="w-3 h-3" />, label: t('status.SUSPICIOUS'), value: doc.suspicious, color: 'var(--status-suspicious)' },
                    { icon: <XCircle className="w-3 h-3" />, label: t('status.HALLUCINATED'), value: doc.hallucinated, color: 'var(--status-hallucinated)' },
                  ].map((m) => (
                    <div
                      key={m.label}
                      className="p-2 rounded-lg text-center"
                      style={{ background: 'rgba(255,255,255,0.025)', border: '1px solid var(--border-subtle)' }}
                    >
                      <div className="flex items-center justify-center gap-1 mb-0.5" style={{ color: m.color }}>
                        {m.icon}
                      </div>
                      <span className="stat-number text-sm block" style={{ color: m.color }}>{m.value}</span>
                      <span className="text-2xs" style={{ color: 'var(--text-xmuted)' }}>{m.label}</span>
                    </div>
                  ))}
                </div>
              </div>

              {/* Card footer */}
              <div className="px-4 pb-4" style={{ borderTop: '1px solid var(--border-subtle)' }}>
                <div className="flex items-center justify-between pt-3">
                  <div className="flex items-center gap-2.5">
                    <IntegrityRing score={doc.integrityScore} size={44} strokeWidth={4} />
                    <div>
                      <p className="text-2xs" style={{ color: 'var(--text-xmuted)' }}>{t('docs.integrityLabel')}</p>
                      <p className="text-xs font-semibold" style={{ color: getIntegrityColor(doc.integrityScore) }}>
                        {getIntegrityLabel(doc.integrityScore)}
                      </p>
                    </div>
                  </div>
                  <button
                    className="inline-flex items-center gap-1 text-xs font-medium transition-colors"
                    style={{ color: 'var(--text-muted)' }}
                    onClick={(e) => { e.stopPropagation(); navigate(`/reports/${doc.id}`); }}
                    onMouseEnter={(e) => (e.currentTarget.style.color = 'var(--text-primary)')}
                    onMouseLeave={(e) => (e.currentTarget.style.color = 'var(--text-muted)')}
                  >
                    {t('common.report')}
                    <ChevronRight className="w-3.5 h-3.5" />
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      ) : (
        /* List View */
        <div
          className="rounded-xl overflow-hidden"
          style={{ border: '1px solid var(--border-subtle)' }}
        >
          {filteredDocs.map((doc) => (
            <div
              key={doc.id}
              onClick={() => navigate(`/reports/${doc.id}`)}
              className="table-row flex items-center gap-4 px-4 py-3 cursor-pointer group"
            >
              <div
                className="p-2 rounded-lg flex-shrink-0"
                style={{ background: 'rgba(255,255,255,0.04)', border: '1px solid var(--border-subtle)' }}
              >
                <FileText className="w-3.5 h-3.5" style={{ color: 'var(--text-muted)' }} />
              </div>
              <div className="flex-1 min-w-0">
                <p className="text-xs font-medium truncate transition-colors group-hover:text-white" style={{ color: 'var(--text-secondary)' }}>
                  {doc.filename}
                </p>
                <p className="text-2xs" style={{ color: 'var(--text-xmuted)' }}>
                  {doc.uploadDate} · {doc.fileSize} · {t('docs.citationsCount', { n: doc.totalCitations })}
                </p>
              </div>
              <div className="hidden sm:flex items-center gap-4 text-xs font-mono font-semibold">
                <span style={{ color: 'var(--status-verified)' }}>{doc.verified}</span>
                <span style={{ color: 'var(--status-suspicious)' }}>{doc.suspicious}</span>
                <span style={{ color: 'var(--status-hallucinated)' }}>{doc.hallucinated}</span>
              </div>
              <span className="text-xs font-mono font-semibold" style={{ color: getIntegrityColor(doc.integrityScore) }}>
                {doc.integrityScore}%
              </span>
              <ChevronRight className="w-3.5 h-3.5 flex-shrink-0 transition-colors" style={{ color: 'var(--text-xmuted)' }} />
            </div>
          ))}
        </div>
      )}

      {/* Upload Modal */}
      <Modal
        isOpen={isUploadModalOpen}
        onClose={() => setIsUploadModalOpen(false)}
        title={t('docs.modalTitle')}
        description={t('docs.modalDesc')}
        maxWidth="lg"
      >
        <FileUpload onAnalyze={handleAnalyzeFromModal} />
      </Modal>

      <AnalysisProgressModal
        isOpen={isAnalyzing}
        currentStep={analysisStep}
        progressPercent={analysisProgress}
        filename={activeFileName}
      />
    </div>
  );
};
