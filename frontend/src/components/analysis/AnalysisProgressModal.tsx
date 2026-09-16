import React from 'react';
import { Check, Loader2, Sparkles, Database, Search, FileCheck } from 'lucide-react';
import { Modal } from '../ui/Modal';
import { AnalysisStepId } from '../../types';

interface AnalysisProgressModalProps {
  isOpen: boolean;
  currentStep: AnalysisStepId;
  progressPercent: number;
  filename: string;
}

export const AnalysisProgressModal: React.FC<AnalysisProgressModalProps> = ({
  isOpen,
  currentStep,
  progressPercent,
  filename,
}) => {
  const steps: {
    id: AnalysisStepId;
    title: string;
    description: string;
    icon: React.ReactNode;
  }[] = [
    {
      id: 'extract',
      title: 'Extract citations & reference list',
      description: 'Parsing PDF text, identifying APA/IEEE markers and mapping in-text claims.',
      icon: <FileCheck className="w-4 h-4" />,
    },
    {
      id: 'verify',
      title: 'Verify academic sources existence',
      description: 'Querying CrossRef, Semantic Scholar & arXiv for authentic publication records.',
      icon: <Database className="w-4 h-4" />,
    },
    {
      id: 'compare',
      title: 'Compare citation context (Sentence-BERT)',
      description: 'Computing semantic similarity and NLI entailment between claim & source abstract.',
      icon: <Search className="w-4 h-4" />,
    },
    {
      id: 'report',
      title: 'Generate decision engine report',
      description: 'Applying neuro-symbolic logic checks and compiling the integrity score.',
      icon: <Sparkles className="w-4 h-4" />,
    },
  ];

  const stepOrder: AnalysisStepId[] = ['extract', 'verify', 'compare', 'report'];
  const currentIndex = stepOrder.indexOf(currentStep);

  return (
    <Modal
      isOpen={isOpen}
      onClose={() => {}} // Non-dismissible while processing
      title="Analyzing Essay Citations"
      description={`Processing "${filename}" through the neuro-symbolic verification pipeline.`}
      maxWidth="md"
    >
      <div className="space-y-6 pt-2">
        {/* Progress Bar */}
        <div className="space-y-1.5">
          <div className="flex justify-between text-xs text-slate-500 font-medium">
            <span>Overall Pipeline Progress</span>
            <span className="font-semibold text-blue-600">{progressPercent}%</span>
          </div>
          <div className="w-full h-2 rounded-full bg-slate-100 overflow-hidden">
            <div
              className="h-full rounded-full bg-blue-600 transition-all duration-500 ease-out"
              style={{ width: `${progressPercent}%` }}
            />
          </div>
        </div>

        {/* Pipeline Stepper */}
        <div className="space-y-3">
          {steps.map((step, idx) => {
            const isCompleted = idx < currentIndex;
            const isCurrent = idx === currentIndex;

            return (
              <div
                key={step.id}
                className={`flex items-start gap-3 p-3 rounded-xl border transition-all ${
                  isCurrent
                    ? 'bg-blue-50/70 border-blue-200 shadow-xs'
                    : isCompleted
                    ? 'bg-emerald-50/40 border-emerald-100'
                    : 'bg-white border-slate-100 opacity-60'
                }`}
              >
                {/* Step Indicator */}
                <div
                  className={`mt-0.5 w-6 h-6 rounded-full flex items-center justify-center shrink-0 text-xs font-semibold ${
                    isCompleted
                      ? 'bg-emerald-600 text-white'
                      : isCurrent
                      ? 'bg-blue-600 text-white animate-pulse'
                      : 'bg-slate-100 text-slate-400'
                  }`}
                >
                  {isCompleted ? (
                    <Check className="w-3.5 h-3.5" />
                  ) : isCurrent ? (
                    <Loader2 className="w-3.5 h-3.5 animate-spin" />
                  ) : (
                    <span>{idx + 1}</span>
                  )}
                </div>

                {/* Step Description */}
                <div className="min-w-0 flex-1">
                  <p
                    className={`text-xs font-semibold ${
                      isCurrent
                        ? 'text-blue-900'
                        : isCompleted
                        ? 'text-emerald-900'
                        : 'text-slate-600'
                    }`}
                  >
                    {step.title}
                  </p>
                  <p className="text-2xs text-slate-500 mt-0.5 leading-relaxed">
                    {step.description}
                  </p>
                </div>
              </div>
            );
          })}
        </div>

        <div className="text-center text-2xs text-slate-400 italic">
          This usually takes just a few seconds...
        </div>
      </div>
    </Modal>
  );
};
