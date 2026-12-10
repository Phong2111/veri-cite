import React, { useState, useRef, useEffect } from 'react';
import { UploadCloud, FileText, AlertCircle, X } from 'lucide-react';
import { Button } from '../ui/Button';
import { api } from '../../services/api';
import { useLanguage } from '../../contexts/LanguageContext';

interface FileUploadProps {
  onAnalyze: (file: File) => void;
  isLoading?: boolean;
  maxFileSizeMB?: number;
}

export const FileUpload: React.FC<FileUploadProps> = ({
  onAnalyze,
  isLoading = false,
  maxFileSizeMB: maxFileSizeMBProp,
}) => {
  const [dragOver, setDragOver] = useState(false);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [policyMaxMB, setPolicyMaxMB] = useState<number>(maxFileSizeMBProp ?? 50);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const { t } = useLanguage();

  useEffect(() => {
    if (typeof maxFileSizeMBProp === 'number' && maxFileSizeMBProp > 0) {
      setPolicyMaxMB(maxFileSizeMBProp);
      return;
    }
    let active = true;
    api
      .getSettings()
      .then((s) => {
        if (active && typeof s.maxFileSizeMB === 'number' && s.maxFileSizeMB > 0) {
          setPolicyMaxMB(s.maxFileSizeMB);
        }
      })
      .catch(() => {});
    return () => {
      active = false;
    };
  }, [maxFileSizeMBProp]);

  const effectiveMaxMB = maxFileSizeMBProp ?? policyMaxMB;

  const handleFile = (file: File) => {
    setError(null);
    if (file.type !== 'application/pdf' && !file.name.toLowerCase().endsWith('.pdf')) {
      setError(t('upload.invalidPdf'));
      return;
    }
    if (file.size > effectiveMaxMB * 1024 * 1024) {
      setError(t('upload.tooLarge', { max: effectiveMaxMB }));
      return;
    }
    setSelectedFile(file);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setDragOver(false);
    if (e.dataTransfer.files?.[0]) handleFile(e.dataTransfer.files[0]);
  };

  const clearFile = () => {
    setSelectedFile(null);
    setError(null);
    if (fileInputRef.current) fileInputRef.current.value = '';
  };

  return (
    <div className="w-full space-y-2.5">
      <input
        type="file"
        ref={fileInputRef}
        accept=".pdf,application/pdf"
        className="hidden"
        onChange={(e) => { if (e.target.files?.[0]) handleFile(e.target.files[0]); }}
      />

      {!selectedFile ? (
        <div
          onDrop={handleDrop}
          onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
          onDragLeave={(e) => { e.preventDefault(); setDragOver(false); }}
          onClick={() => fileInputRef.current?.click()}
          className={`upload-zone cursor-pointer px-8 py-10 flex flex-col items-center justify-center text-center gap-4 ${dragOver ? 'drag-over' : ''}`}
          style={{ minHeight: '180px' }}
        >
          <div
            className="p-3.5 rounded-xl transition-all duration-200"
            style={{
              background: dragOver ? 'rgba(255,255,255,0.06)' : 'rgba(255,255,255,0.03)',
              border: '1px solid var(--border-subtle)',
            }}
          >
            <UploadCloud
              className="w-7 h-7 transition-colors duration-200"
              style={{ color: dragOver ? 'var(--text-secondary)' : 'var(--text-muted)' }}
            />
          </div>

          <div className="space-y-1">
            <p className="text-sm font-medium" style={{ color: 'var(--text-secondary)' }}>
              {dragOver ? t('upload.dropRelease') : t('upload.dropHint')}
            </p>
            <p className="text-xs" style={{ color: 'var(--text-muted)' }}>
              {t('upload.formatHint', { max: effectiveMaxMB })}
            </p>
          </div>

          {/* Capability chips */}
          <div className="flex flex-wrap gap-1.5 justify-center">
            {['APA 7th', 'IEEE', 'CrossRef', 'Semantic Scholar'].map((tag) => (
              <span
                key={tag}
                className="text-2xs px-2 py-0.5 rounded font-mono"
                style={{
                  background: 'rgba(255,255,255,0.03)',
                  border: '1px solid var(--border-subtle)',
                  color: 'var(--text-xmuted)',
                }}
              >
                {tag}
              </span>
            ))}
          </div>
        </div>
      ) : (
        <div
          className="p-4 rounded-xl flex flex-col gap-3 animate-slide-up"
          style={{ background: 'var(--bg-card)', border: '1px solid var(--border-subtle)' }}
        >
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3 min-w-0">
              <div
                className="p-2.5 rounded-lg flex-shrink-0"
                style={{ background: 'rgba(255,255,255,0.04)', border: '1px solid var(--border-subtle)' }}
              >
                <FileText className="w-4 h-4" style={{ color: 'var(--text-muted)' }} />
              </div>
              <div className="min-w-0">
                <p className="text-xs font-medium truncate" style={{ color: 'var(--text-primary)' }}>
                  {selectedFile.name}
                </p>
                <p className="text-2xs mt-0.5" style={{ color: 'var(--text-muted)' }}>
                  {(selectedFile.size / (1024 * 1024)).toFixed(2)} MB
                  <span className="ml-2" style={{ color: 'var(--status-verified)' }}>{t('upload.ready')}</span>
                </p>
              </div>
            </div>
            <button
              onClick={clearFile}
              disabled={isLoading}
              className="p-1 rounded transition-colors flex-shrink-0"
              style={{ color: 'var(--text-muted)' }}
              onMouseEnter={(e) => (e.currentTarget.style.color = 'var(--text-secondary)')}
              onMouseLeave={(e) => (e.currentTarget.style.color = 'var(--text-muted)')}
            >
              <X className="w-4 h-4" />
            </button>
          </div>

          <div className="flex items-center justify-between pt-3" style={{ borderTop: '1px solid var(--border-subtle)' }}>
            <span className="text-2xs" style={{ color: 'var(--text-xmuted)' }}>
              {t('upload.extractNote')}
            </span>
            <Button
              id="analyze-essay-btn"
              size="sm"
              onClick={() => onAnalyze(selectedFile)}
              loading={isLoading}
            >
              {isLoading ? t('upload.analyzing') : t('upload.analyzeBtn')}
            </Button>
          </div>
        </div>
      )}

      {error && (
        <div
          className="flex items-center gap-2 px-3.5 py-2.5 rounded-lg text-xs"
          style={{
            background: 'rgba(239,68,68,0.07)',
            border: '1px solid rgba(239,68,68,0.18)',
            color: 'var(--status-hallucinated)',
          }}
        >
          <AlertCircle className="w-3.5 h-3.5 flex-shrink-0" />
          <span>{error}</span>
        </div>
      )}
    </div>
  );
};
