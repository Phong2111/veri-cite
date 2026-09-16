import React from 'react';
import { CheckCircle2, AlertTriangle, XCircle, HelpCircle, AlertCircle } from 'lucide-react';
import { CitationStatus } from '../../types';

interface CitationBadgeProps {
  status: CitationStatus;
  size?: 'sm' | 'md';
  showIcon?: boolean;
}

export const CitationBadge: React.FC<CitationBadgeProps> = ({
  status,
  size = 'md',
  showIcon = true,
}) => {
  const configs: Record<
    CitationStatus,
    {
      label: string;
      bg: string;
      text: string;
      border: string;
      icon: React.ReactNode;
    }
  > = {
    VERIFIED: {
      label: 'Verified',
      bg: 'bg-emerald-50',
      text: 'text-emerald-700',
      border: 'border-emerald-200',
      icon: <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600 shrink-0" />,
    },
    SUSPICIOUS: {
      label: 'Suspicious',
      bg: 'bg-amber-50',
      text: 'text-amber-800',
      border: 'border-amber-200',
      icon: <AlertTriangle className="w-3.5 h-3.5 text-amber-600 shrink-0" />,
    },
    HALLUCINATED: {
      label: 'Hallucinated',
      bg: 'bg-rose-50',
      text: 'text-rose-700',
      border: 'border-rose-200',
      icon: <XCircle className="w-3.5 h-3.5 text-rose-600 shrink-0" />,
    },
    METADATA_MISMATCH: {
      label: 'Metadata Mismatch',
      bg: 'bg-orange-50',
      text: 'text-orange-700',
      border: 'border-orange-200',
      icon: <AlertCircle className="w-3.5 h-3.5 text-orange-600 shrink-0" />,
    },
    UNVERIFIABLE: {
      label: 'Unverifiable',
      bg: 'bg-slate-100',
      text: 'text-slate-600',
      border: 'border-slate-200',
      icon: <HelpCircle className="w-3.5 h-3.5 text-slate-500 shrink-0" />,
    },
  };

  const config = configs[status] || configs.UNVERIFIABLE;
  const sizeClasses =
    size === 'sm' ? 'px-2 py-0.5 text-2xs gap-1' : 'px-2.5 py-1 text-xs gap-1.5 font-medium';

  return (
    <span
      className={`inline-flex items-center rounded-full border ${config.bg} ${config.text} ${config.border} ${sizeClasses} whitespace-nowrap`}
    >
      {showIcon && config.icon}
      <span>{config.label}</span>
    </span>
  );
};
