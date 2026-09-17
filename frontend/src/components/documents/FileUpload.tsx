import React, { useState, useRef } from 'react';
import { UploadCloud, FileText, AlertCircle, X, Zap, Shield, Cpu } from 'lucide-react';
import { Button } from '../ui/Button';

interface FileUploadProps {
  onAnalyze: (file: File) => void;
  isLoading?: boolean;
}

export const FileUpload: React.FC<FileUploadProps> = ({ onAnalyze, isLoading = false }) => {
  const [dragOver, setDragOver] = useState(false);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [error, setError] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleFile = (file: File) => {
    setError(null);
    if (file.type !== 'application/pdf' && !file.name.endsWith('.pdf')) {
      setError('Please select a valid PDF file. Other formats are not supported.');
      return;
    }
    if (file.size > 25 * 1024 * 1024) {
      setError('File is too large. Maximum supported essay size is 25 MB.');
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

  const features = [
    { icon: <Shield className="w-3.5 h-3.5" />, text: 'APA & IEEE citation formats' },
    { icon: <Cpu className="w-3.5 h-3.5" />, text: 'Neuro-symbolic AI analysis' },
    { icon: <Zap className="w-3.5 h-3.5" />, text: '3-layer verification pipeline' },
  ];

  return (
    <div className="w-full space-y-3">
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
          className={`upload-zone rounded-2xl cursor-pointer p-10 flex flex-col items-center justify-center text-center gap-4 transition-all duration-300 ${dragOver ? 'drag-over' : ''}`}
          style={{ minHeight: '220px' }}
        >
          {/* Floating upload icon */}
          <div className="relative">
            <div
              className={`p-5 rounded-3xl transition-all duration-300 ${dragOver ? 'animate-float' : ''}`}
              style={{
                background: dragOver
                  ? 'rgba(59,130,246,0.2)'
                  : 'rgba(59,130,246,0.08)',
                border: '1px solid rgba(59,130,246,0.25)',
              }}
            >
              <UploadCloud className={`w-10 h-10 transition-colors duration-300 ${dragOver ? 'text-blue-400' : 'text-blue-500/70'}`} />
            </div>
            {/* Pulse rings when dragging */}
            {dragOver && (
              <>
                <div className="absolute inset-0 rounded-3xl border border-blue-500/30 animate-ping" />
              </>
            )}
          </div>

          <div className="space-y-1">
            <p className="text-sm font-semibold text-slate-200">
              {dragOver ? 'Drop it here!' : 'Drag & drop your essay PDF'}
            </p>
            <p className="text-xs text-slate-500">
              or{' '}
              <span className="text-blue-400 underline underline-offset-2 cursor-pointer hover:text-blue-300 transition-colors">
                browse files
              </span>
              {' '}— max 25 MB
            </p>
          </div>

          {/* Feature chips */}
          <div className="flex flex-wrap gap-2 justify-center">
            {features.map((f, i) => (
              <div key={i} className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-2xs font-medium text-slate-500"
                style={{ background: 'rgba(255,255,255,0.05)', border: '1px solid rgba(255,255,255,0.07)' }}>
                <span className="text-slate-600">{f.icon}</span>
                {f.text}
              </div>
            ))}
          </div>
        </div>
      ) : (
        <div className="glass rounded-2xl p-5 space-y-4 animate-slide-up">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4 min-w-0">
              <div className="p-3 rounded-2xl flex-shrink-0"
                style={{ background: 'rgba(59,130,246,0.1)', border: '1px solid rgba(59,130,246,0.2)' }}>
                <FileText className="w-6 h-6 text-blue-400" />
              </div>
              <div className="min-w-0">
                <p className="text-sm font-semibold text-slate-200 truncate">{selectedFile.name}</p>
                <p className="text-xs text-slate-500 mt-0.5">
                  {(selectedFile.size / (1024 * 1024)).toFixed(2)} MB
                  <span className="ml-2 text-emerald-400">✓ Ready for analysis</span>
                </p>
              </div>
            </div>
            <button
              onClick={clearFile}
              disabled={isLoading}
              className="p-1.5 rounded-xl text-slate-600 hover:text-slate-300 hover:bg-white/8 transition-colors flex-shrink-0"
            >
              <X className="w-4 h-4" />
            </button>
          </div>

          <div className="pt-3 flex items-center justify-between"
            style={{ borderTop: '1px solid rgba(255,255,255,0.06)' }}>
            <span className="text-2xs text-slate-500">
              Extracts in-text citations & references list
            </span>
            <Button
              size="md"
              onClick={() => onAnalyze(selectedFile)}
              loading={isLoading}
            >
              {isLoading ? 'Analyzing…' : 'Analyze Essay'}
            </Button>
          </div>
        </div>
      )}

      {error && (
        <div className="flex items-center gap-2.5 p-3.5 rounded-xl text-xs"
          style={{ background: 'rgba(244,63,94,0.08)', border: '1px solid rgba(244,63,94,0.2)', color: '#fb7185' }}>
          <AlertCircle className="w-4 h-4 flex-shrink-0" />
          <span>{error}</span>
        </div>
      )}
    </div>
  );
};
