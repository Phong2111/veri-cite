import React from 'react';
import { Check, Loader2, Database, Search, FileCheck, Brain } from 'lucide-react';
import { AnalysisStepId } from '../../types';

interface AnalysisProgressModalProps {
  isOpen: boolean;
  currentStep: AnalysisStepId;
  progressPercent: number;
  filename: string;
}

const steps: { id: AnalysisStepId; title: string; description: string; icon: React.ReactNode }[] = [
  {
    id: 'extract',
    title: 'Symbolic Parser',
    description: 'Parsing PDF, extracting APA/IEEE citations and mapping in-text markers.',
    icon: <FileCheck className="w-3.5 h-3.5" />,
  },
  {
    id: 'verify',
    title: 'Existence Validator',
    description: 'Querying CrossRef, Semantic Scholar and OpenAlex for source existence.',
    icon: <Database className="w-3.5 h-3.5" />,
  },
  {
    id: 'compare',
    title: 'Similarity Checker',
    description: 'Computing cosine similarity via Sentence-BERT (all-MiniLM-L6-v2).',
    icon: <Search className="w-3.5 h-3.5" />,
  },
  {
    id: 'report',
    title: 'Decision Engine',
    description: 'Applying neuro-symbolic logic rules, computing integrity score.',
    icon: <Brain className="w-3.5 h-3.5" />,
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
        style={{ background: 'rgba(0,0,0,0.8)' }}
      />

      {/* Panel */}
      <div
        className="relative w-full max-w-md animate-slide-up overflow-hidden rounded-xl"
        style={{
          background: 'var(--bg-elevated)',
          border: '1px solid var(--border-default)',
          boxShadow: '0 25px 50px rgba(0,0,0,0.6)',
        }}
      >
        {/* Header */}
        <div
          className="px-5 py-4 flex items-center gap-3"
          style={{ borderBottom: '1px solid var(--border-subtle)' }}
        >
          <div
            className="w-8 h-8 rounded-lg flex items-center justify-center flex-shrink-0"
            style={{ background: 'rgba(255,255,255,0.06)', border: '1px solid var(--border-subtle)' }}
          >
            <Loader2 className="w-4 h-4 animate-spin-slow" style={{ color: 'var(--text-secondary)' }} />
          </div>
          <div className="min-w-0">
            <h2 className="text-sm font-semibold" style={{ color: 'var(--text-primary)' }}>
              Analyzing essay
            </h2>
            <p className="text-2xs truncate max-w-[280px] mt-0.5" style={{ color: 'var(--text-muted)' }}>
              {filename}
            </p>
          </div>
        </div>

        <div className="px-5 py-4 space-y-4">
          {/* Progress bar */}
          <div className="space-y-1.5">
            <div className="flex justify-between text-2xs">
              <span style={{ color: 'var(--text-muted)' }}>Pipeline progress</span>
              <span className="font-mono font-semibold" style={{ color: 'var(--text-secondary)' }}>
                {progressPercent}%
              </span>
            </div>
            <div className="w-full h-1 rounded-full overflow-hidden" style={{ background: 'var(--border-subtle)' }}>
              <div
                className="h-full rounded-full transition-all duration-500 ease-out"
                style={{
                  width: `${progressPercent}%`,
                  background: 'var(--text-secondary)',
                }}
              />
            </div>
          </div>

          {/* Steps */}
          <div className="space-y-1.5">
            {steps.map((step, idx) => {
              const isCompleted = idx < currentIndex;
              const isCurrent = idx === currentIndex;
              const isPending = idx > currentIndex;

              return (
                <div
                  key={step.id}
                  className="flex items-start gap-3 px-3 py-2.5 rounded-lg transition-all duration-200"
                  style={{
                    background: isCurrent
                      ? 'rgba(255,255,255,0.04)'
                      : isCompleted
                      ? 'transparent'
                      : 'transparent',
                    border: isCurrent
                      ? '1px solid var(--border-subtle)'
                      : '1px solid transparent',
                    opacity: isPending ? 0.4 : 1,
                  }}
                >
                  {/* Indicator */}
                  <div
                    className="w-6 h-6 rounded-full flex items-center justify-center flex-shrink-0 mt-0.5"
                    style={{
                      background: isCompleted
                        ? 'var(--status-verified-bg)'
                        : isCurrent
                        ? 'rgba(255,255,255,0.08)'
                        : 'rgba(255,255,255,0.03)',
                      border: `1px solid ${
                        isCompleted
                          ? 'var(--status-verified-border)'
                          : isCurrent
                          ? 'var(--border-default)'
                          : 'var(--border-subtle)'
                      }`,
                    }}
                  >
                    {isCompleted ? (
                      <Check className="w-3 h-3" style={{ color: 'var(--status-verified)' }} />
                    ) : isCurrent ? (
                      <Loader2 className="w-3 h-3 animate-spin-slow" style={{ color: 'var(--text-secondary)' }} />
                    ) : (
                      <span className="text-2xs font-mono" style={{ color: 'var(--text-xmuted)' }}>
                        {idx + 1}
                      </span>
                    )}
                  </div>

                  {/* Content */}
                  <div className="flex-1 min-w-0">
                    <p
                      className="text-xs font-medium"
                      style={{
                        color: isCompleted
                          ? 'var(--status-verified)'
                          : isCurrent
                          ? 'var(--text-primary)'
                          : 'var(--text-muted)',
                      }}
                    >
                      {step.title}
                    </p>
                    <p className="text-2xs mt-0.5 leading-relaxed" style={{ color: 'var(--text-xmuted)' }}>
                      {step.description}
                    </p>
                  </div>
                </div>
              );
            })}
          </div>

          <p className="text-center text-2xs" style={{ color: 'var(--text-xmuted)' }}>
            Usually takes 10–30 seconds
          </p>
        </div>
      </div>
    </div>
  );
};
