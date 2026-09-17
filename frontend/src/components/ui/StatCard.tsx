import React, { useEffect, useState } from 'react';

interface StatCardProps {
  label: string;
  value: number;
  sublabel?: string;
  variant?: 'default' | 'verified' | 'suspicious' | 'hallucinated' | 'mismatch';
  icon?: React.ReactNode;
}

const variantStyles = {
  default: {
    bg: 'rgba(59,130,246,0.07)',
    border: 'rgba(59,130,246,0.2)',
    text: '#60a5fa',
    glow: '0 0 20px rgba(59,130,246,0.1)',
  },
  verified: {
    bg: 'rgba(16,185,129,0.07)',
    border: 'rgba(16,185,129,0.2)',
    text: '#34d399',
    glow: '0 0 20px rgba(16,185,129,0.1)',
  },
  suspicious: {
    bg: 'rgba(245,158,11,0.07)',
    border: 'rgba(245,158,11,0.2)',
    text: '#fbbf24',
    glow: '0 0 20px rgba(245,158,11,0.1)',
  },
  hallucinated: {
    bg: 'rgba(244,63,94,0.07)',
    border: 'rgba(244,63,94,0.2)',
    text: '#fb7185',
    glow: '0 0 20px rgba(244,63,94,0.1)',
  },
  mismatch: {
    bg: 'rgba(249,115,22,0.07)',
    border: 'rgba(249,115,22,0.2)',
    text: '#fb923c',
    glow: '0 0 20px rgba(249,115,22,0.1)',
  },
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

  // Animate counter on mount
  useEffect(() => {
    let start = 0;
    const duration = 600;
    const step = Math.ceil(value / (duration / 16));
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
      className="rounded-2xl p-5 transition-all duration-200 hover:-translate-y-0.5"
      style={{
        background: styles.bg,
        border: `1px solid ${styles.border}`,
        boxShadow: styles.glow,
      }}
    >
      {/* Icon + Label row */}
      <div className="flex items-center justify-between mb-3">
        <span className="text-xs font-semibold text-slate-400 uppercase tracking-wide">{label}</span>
        {icon && (
          <div className="p-1.5 rounded-lg" style={{ background: styles.bg, border: `1px solid ${styles.border}` }}>
            <span style={{ color: styles.text }}>{icon}</span>
          </div>
        )}
      </div>

      {/* Big number */}
      <div className="stat-number text-3xl" style={{ color: styles.text }}>
        {displayValue.toLocaleString()}
      </div>

      {/* Sublabel */}
      {sublabel && (
        <p className="mt-1.5 text-2xs text-slate-500">{sublabel}</p>
      )}
    </div>
  );
};
