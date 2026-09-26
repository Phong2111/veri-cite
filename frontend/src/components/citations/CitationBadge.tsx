import React from 'react';
import { CitationStatus } from '../../types';

interface CitationBadgeProps {
  status: CitationStatus;
  size?: 'sm' | 'md';
}

const badgeConfig: Record<CitationStatus, { label: string; cls: string }> = {
  VERIFIED:          { label: 'Verified',      cls: 'badge-verified' },
  SUSPICIOUS:        { label: 'Suspicious',    cls: 'badge-suspicious' },
  HALLUCINATED:      { label: 'Hallucinated',  cls: 'badge-hallucinated' },
  METADATA_MISMATCH: { label: 'Mismatch',      cls: 'badge-mismatch' },
  UNVERIFIABLE:      { label: 'Unverifiable',  cls: 'badge-unverifiable' },
  UNVERIFIED:        { label: 'Unverified',    cls: 'badge-unverified' },
};

export const CitationBadge: React.FC<CitationBadgeProps> = ({ status, size = 'md' }) => {
  const config = badgeConfig[status];
  return (
    <span
      className={`badge ${config.cls}`}
      style={size === 'sm' ? { fontSize: '10px', padding: '2px 6px' } : undefined}
    >
      {config.label}
    </span>
  );
};
