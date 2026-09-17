import React from 'react';
import { CitationStatus } from '../../types';

interface CitationBadgeProps {
  status: CitationStatus;
  size?: 'sm' | 'md';
}

const badgeConfig: Record<CitationStatus, { label: string; cls: string; dot: string }> = {
  VERIFIED:          { label: 'Verified',      cls: 'badge-verified',    dot: 'bg-emerald-400' },
  SUSPICIOUS:        { label: 'Suspicious',    cls: 'badge-suspicious',  dot: 'bg-amber-400' },
  HALLUCINATED:      { label: 'Hallucinated',  cls: 'badge-hallucinated', dot: 'bg-rose-400' },
  METADATA_MISMATCH: { label: 'Mismatch',      cls: 'badge-mismatch',    dot: 'bg-orange-400' },
  UNVERIFIABLE:      { label: 'Unverifiable',  cls: 'badge-unverifiable', dot: 'bg-slate-400' },
};

export const CitationBadge: React.FC<CitationBadgeProps> = ({ status, size = 'md' }) => {
  const config = badgeConfig[status];
  const textSize = size === 'sm' ? 'text-2xs px-2 py-0.5' : 'text-xs px-2.5 py-1';

  return (
    <span className={`inline-flex items-center gap-1.5 rounded-full font-semibold ${textSize} ${config.cls}`}>
      <span className={`w-1.5 h-1.5 rounded-full ${config.dot}`} />
      {config.label}
    </span>
  );
};
