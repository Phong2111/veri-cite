import React from 'react';
import { Check, Loader2, Sparkles, Database, Search, FileCheck } from 'lucide-react';
import { AnalysisStepId } from '../../types';

interface AnalysisProgressModalProps {
  isOpen: boolean;
  currentStep: AnalysisStepId;
  progressPercent: number;
  filename: string;
}

const steps: { id: AnalysisStepId; title: string; description: string; icon: React.ReactNode; color: string }[] = [
  {
    id: 'extract',
    title: 'Symbolic Parser',
    description: 'Parsing PDF, extracting APA/IEEE citations & mapping in-text markers.',
    icon: <FileCheck className="w-4 h-4" />,
    color: '#3b82f6',
  },
  {
    id: 'verify',
    title: 'Existence Validator',
    description: 'Querying CrossRef, Semantic Scholar & OpenAlex for source existence.',
    icon: <Database className="w-4 h-4" />,
    color: '#6366f1',
  },
  {
    id: 'compare',
    title: 'Neuro Similarity Checker',
    description: 'Computing cosine similarity via Sentence-BERT (all-MiniLM-L6-v2).',
    icon: <Search className="w-4 h-4" />,
    color: '#8b5cf6',
  },
  {
    id: 'report',
    title: 'Decision Engine',
    description: 'Applying neuro-symbolic logic rules, computing integrity score.',
    icon: <Sparkles className="w-4 h-4" />,
    color: '#a78bfa',
  },
];

const stepOrder: AnalysisStepId[] = ['extract', 'verify', 'compare', 'report'];

export const AnalysisProgressModal: React.FC<AnalysisProgressModalProps> = ({
  isOpen,
  currentStep,
  progressPercent,
  filename,
}) => {
  if (!isOpen) return null;

  const currentIndex = stepOrder.indexOf(currentStep);

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
      {/* Backdrop */}
      <div
        className="absolute inset-0 animate-fade-in"
        style={{ background: 'rgba(0,0,0,0.8)', backdropFilter: 'blur(12px)' }}
      />

      {/* Modal Panel */}
      <div
        className="relative w-full max-w-md animate-slide-up space-y-0 overflow-hidden"
        style={{
          background: 'rgba(16,24,40,0.97)',
          border: '1px solid rgba(255,255,255,0.1)',
          borderRadius: '24px',
          boxShadow: '0 30px 80px rgba(0,0,0,0.6), 0 0 60px rgba(59,130,246,0.08)',
        }}
      >
        {/* Header with gradient top bar */}
        <div style={{ background: 'linear-gradient(90deg, rgba(59,130,246,0.15) 0%, rgba(99,102,241,0.1) 100%)', borderBottom: '1px solid rgba(255,255,255,0.06)' }}
          className="px-6 py-5">
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-xl animate-pulse-glow"
              style={{ background: 'rgba(59,130,246,0.15)', border: '1px solid rgba(59,130,246,0.3)' }}>
              <Loader2 className="w-5 h-5 text-blue-400 animate-spin" />
            </div>
            <div>
              <h2 className="font-display font-bold text-base text-white">Analyzing Essay</h2>
              <p className="text-2xs text-slate-500 truncate max-w-xs mt-0.5">"{filename}"</p>
            </div>
          </div>
        </div>

        <div className="px-6 py-5 space-y-5">
          {/* Progress Bar */}
          <div className="space-y-2">
            <div className="flex justify-between text-xs font-medium">
              <span className="text-slate-400">Pipeline Progress</span>
              <span className="text-blue-400 font-bold">{progressPercent}%</span>
            </div>
            <div className="w-full h-2 rounded-full overflow-hidden" style={{ background: 'rgba(255,255,255,0.06)' }}>
              <div
                className="h-full rounded-full transition-all duration-500 ease-out"
                style={{
                  width: `${progressPercent}%`,
                  background: 'linear-gradient(90deg, #3b82f6, #6366f1)',
                  boxShadow: '0 0 10px rgba(59,130,246,0.4)',
                }}
              />
            </div>
          </div>

          {/* Pipeline Steps */}
          <div className="space-y-2">
            {steps.map((step, idx) => {
              const isCompleted = idx < currentIndex;
              const isCurrent = idx === currentIndex;
              const isPending = idx > currentIndex;

              return (
                <div
                  key={step.id}
                  className="flex items-start gap-3.5 p-3.5 rounded-2xl transition-all duration-300"
                  style={{
                    background: isCurrent
                      ? `rgba(59,130,246,0.07)`
                      : isCompleted
                      ? 'rgba(16,185,129,0.05)'
                      : 'rgba(255,255,255,0.02)',
                    border: isCurrent
                      ? '1px solid rgba(59,130,246,0.2)'
                      : isCompleted
                      ? '1px solid rgba(16,185,129,0.15)'
                      : '1px solid rgba(255,255,255,0.04)',
                    opacity: isPending ? 0.45 : 1,
                  }}
                >
                  {/* Status indicator */}
                  <div
                    className="w-7 h-7 rounded-full flex items-center justify-center flex-shrink-0 text-xs font-bold mt-0.5 transition-all"
                    style={{
                      background: isCompleted
                        ? 'rgba(16,185,129,0.15)'
                        : isCurrent
                        ? 'rgba(59,130,246,0.2)'
                        : 'rgba(255,255,255,0.05)',
                      border: isCompleted
                        ? '1px solid rgba(16,185,129,0.3)'
                        : isCurrent
                        ? '1px solid rgba(59,130,246,0.4)'
                        : '1px solid rgba(255,255,255,0.08)',
                    }}
                  >
                    {isCompleted ? (
                      <Check className="w-3.5 h-3.5 text-emerald-400" />
                    ) : isCurrent ? (
                      <Loader2 className="w-3.5 h-3.5 text-blue-400 animate-spin" />
                    ) : (
                      <span className="text-slate-600">{idx + 1}</span>
                    )}
                  </div>

                  {/* Content */}
                  <div className="flex-1 min-w-0">
                    <p className={`text-xs font-semibold ${isCompleted ? 'text-emerald-400' : isCurrent ? 'text-blue-300' : 'text-slate-500'}`}>
                      {step.title}
                    </p>
                    <p className="text-2xs text-slate-600 mt-0.5 leading-relaxed">{step.description}</p>
                  </div>
                </div>
              );
            })}
          </div>

          <p className="text-center text-2xs italic" style={{ color: 'rgba(100,116,139,0.6)' }}>
            This usually takes 10–30 seconds…
          </p>
        </div>
      </div>
    </div>
  );
};
