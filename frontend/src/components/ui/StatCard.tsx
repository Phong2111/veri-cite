import React, { useEffect, useState } from 'react';

interface StatCardProps {
  label: string;
  value: number;
  sublabel?: string;
  variant?: 'default' | 'verified' | 'suspicious' | 'hallucinated' | 'mismatch';
  icon?: React.ReactNode;
}

const variantStyles: Record<string, { text: string; iconColor: string }> = {
  default:     { text: 'var(--text-primary)',        iconColor: 'var(--text-muted)' },
  verified:    { text: 'var(--status-verified)',     iconColor: 'var(--status-verified)' },
  suspicious:  { text: 'var(--status-suspicious)',  iconColor: 'var(--status-suspicious)' },
  hallucinated:{ text: 'var(--status-hallucinated)',iconColor: 'var(--status-hallucinated)' },
  mismatch:    { text: 'var(--status-mismatch)',    iconColor: 'var(--status-mismatch)' },
};

export const StatCard: React.FC<StatCardProps> = ({
  label,
  value,
  sublabel,
  variant = 'default',
  icon,
}) => {
  const [displayValue, setDisplayValue] = useState(0);
  const styles = variantStyles[variant];

  useEffect(() => {
    let start = 0;
    const duration = 500;
    const step = Math.max(1, Math.ceil(value / (duration / 16)));
    const timer = setInterval(() => {
      start += step;
      if (start >= value) {
        setDisplayValue(value);
        clearInterval(timer);
      } else {
        setDisplayValue(start);
      }
    }, 16);
    return () => clearInterval(timer);
  }, [value]);

  return (
    <div
      className="card-flat p-5 flex flex-col gap-3"
    >
      {/* Icon + label */}
      <div className="flex items-center justify-between">
        <span className="text-xs font-medium" style={{ color: 'var(--text-muted)' }}>
          {label}
        </span>
        {icon && (
          <span style={{ color: styles.iconColor }} className="opacity-70">
            {icon}
          </span>
        )}
      </div>

      {/* Big number */}
      <div className="stat-number text-3xl tracking-tight animate-count-up" style={{ color: styles.text }}>
        {displayValue.toLocaleString()}
      </div>

      {/* Sublabel */}
      {sublabel && (
        <p className="text-2xs" style={{ color: 'var(--text-xmuted)' }}>
          {sublabel}
        </p>
      )}
    </div>
  );
};
