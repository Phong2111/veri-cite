import React from 'react';

interface ProgressBarProps {
  value: number; // 0 to 100
  max?: number;
  size?: 'sm' | 'md' | 'lg';
  color?: 'blue' | 'emerald' | 'amber' | 'rose';
  segments?: {
    value: number;
    color: string;
    label?: string;
  }[];
  showLabel?: boolean;
  className?: string;
}

export const ProgressBar: React.FC<ProgressBarProps> = ({
  value,
  max = 100,
  size = 'md',
  color = 'blue',
  segments,
  showLabel = false,
  className = '',
}) => {
  const percentage = Math.min(Math.max((value / max) * 100, 0), 100);

  const sizeStyles = {
    sm: 'h-1.5',
    md: 'h-2.5',
    lg: 'h-4',
  };

  const colorStyles = {
    blue: 'bg-blue-600',
    emerald: 'bg-emerald-500',
    amber: 'bg-amber-500',
    rose: 'bg-rose-500',
  };

  if (segments && segments.length > 0) {
    const total = segments.reduce((acc, s) => acc + s.value, 0) || 1;
    return (
      <div className={`w-full ${className}`}>
        <div
          className={`w-full overflow-hidden rounded-full bg-slate-100 flex ${sizeStyles[size]}`}
        >
          {segments.map((seg, idx) => {
            const segPercent = (seg.value / total) * 100;
            if (segPercent <= 0) return null;
            return (
              <div
                key={idx}
                style={{ width: `${segPercent}%` }}
                className={`${seg.color} transition-all duration-300 first:rounded-l-full last:rounded-r-full`}
                title={seg.label}
              />
            );
          })}
        </div>
      </div>
    );
  }

  return (
    <div className={`w-full ${className}`}>
      {showLabel && (
        <div className="flex justify-between text-xs text-slate-500 mb-1">
          <span>Progress</span>
          <span className="font-medium text-slate-700">{Math.round(percentage)}%</span>
        </div>
      )}
      <div
        className={`w-full overflow-hidden rounded-full bg-slate-100 ${sizeStyles[size]}`}
      >
        <div
          className={`h-full rounded-full transition-all duration-300 ${colorStyles[color]}`}
          style={{ width: `${percentage}%` }}
        />
      </div>
    </div>
  );
};
