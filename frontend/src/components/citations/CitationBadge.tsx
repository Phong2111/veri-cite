import React from 'react';
import { CitationStatus } from '../../types';
import { useLanguage } from '../../contexts/LanguageContext';
import { citationStatusLabel } from '../../i18n';

interface CitationBadgeProps {
  status: CitationStatus;
  size?: 'sm' | 'md';
}

const badgeCls: Record<CitationStatus, string> = {
  VERIFIED: 'badge-verified',
  SUSPICIOUS: 'badge-suspicious',
  HALLUCINATED: 'badge-hallucinated',
  METADATA_MISMATCH: 'badge-mismatch',
  UNVERIFIABLE: 'badge-unverifiable',
  UNVERIFIED: 'badge-unverified',
};

export const CitationBadge: React.FC<CitationBadgeProps> = ({ status, size = 'md' }) => {
  const { lang } = useLanguage();
  const cls = badgeCls[status] || 'badge-unverifiable';
  return (
    <span
      className={`badge ${cls}`}
      style={size === 'sm' ? { fontSize: '10px', padding: '2px 6px' } : undefined}
    >
      {citationStatusLabel(lang, status)}
    </span>
  );
};
