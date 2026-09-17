import React from 'react';

interface ProgressBarProps {
  value: number; // 0–100 (used if no segments)
  size?: 'xs' | 'sm' | 'md';
  segments?: { value: number; color: string; label: string }[];
  showLabel?: boolean;
  animated?: boolean;
}

const sizeH = { xs: 'h-1', sm: 'h-1.5', md: 'h-2' };

export const ProgressBar: React.FC<ProgressBarProps> = ({
  value,
  size = 'md',
  segments,
  showLabel = false,
  animated = true,
}) => {
  if (segments && segments.length > 0) {
    const total = segments.reduce((sum, s) => sum + s.value, 0) || 1;
    return (
      <div className="space-y-1.5">
        <div className={`w-full ${sizeH[size]} rounded-full overflow-hidden flex`}
          style={{ background: 'rgba(255,255,255,0.06)' }}>
          {segments.map((seg, i) => (
            <div
              key={i}
              className={`${sizeH[size]} ${seg.color} ${animated ? 'animate-fill-bar' : ''} first:rounded-l-full last:rounded-r-full`}
              style={{ width: `${(seg.value / total) * 100}%`, '--bar-width': `${(seg.value / total) * 100}%` } as React.CSSProperties}
              title={`${seg.label}: ${seg.value}`}
            />
          ))}
        </div>
        {showLabel && segments.length > 0 && (
          <div className="flex items-center gap-3 flex-wrap">
            {segments.map((seg, i) => (
              <div key={i} className="flex items-center gap-1.5">
                <div className={`w-2 h-2 rounded-full ${seg.color}`} />
                <span className="text-2xs text-slate-500">{seg.label} ({seg.value})</span>
              </div>
            ))}
          </div>
        )}
      </div>
    );
  }

  return (
    <div className={`w-full ${sizeH[size]} rounded-full overflow-hidden`}
      style={{ background: 'rgba(255,255,255,0.06)' }}>
      <div
        className={`${sizeH[size]} rounded-full ${animated ? 'transition-all duration-700' : ''}`}
        style={{
          width: `${Math.min(100, Math.max(0, value))}%`,
          background: 'linear-gradient(90deg, #3b82f6, #6366f1)',
        }}
      />
    </div>
  );
};
