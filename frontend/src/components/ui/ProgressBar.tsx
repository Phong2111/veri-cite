import React from 'react';

interface ProgressBarProps {
  value: number; // 0–100 (used if no segments)
  size?: 'xs' | 'sm' | 'md';
  segments?: { value: number; color: string; label: string }[];
  showLabel?: boolean;
  animated?: boolean;
}

const sizeH = { xs: 'h-px', sm: 'h-1', md: 'h-1.5' };

const segmentColors: Record<string, string> = {
  'bg-emerald-500': 'var(--status-verified)',
  'bg-amber-500':   'var(--status-suspicious)',
  'bg-rose-500':    'var(--status-hallucinated)',
  'bg-orange-500':  'var(--status-mismatch)',
  'bg-slate-500':   'var(--text-muted)',
};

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
      <div className="space-y-2">
        <div
          className={`w-full ${sizeH[size]} rounded-full overflow-hidden flex`}
          style={{ background: 'var(--border-subtle)' }}
        >
          {segments.map((seg, i) => {
            const pct = (seg.value / total) * 100;
            const bg = segmentColors[seg.color] || seg.color;
            return (
              <div
                key={i}
                className={`${sizeH[size]} ${animated ? 'animate-fill-bar' : ''}`}
                style={{
                  width: `${pct}%`,
                  background: bg,
                  '--bar-width': `${pct}%`,
                } as React.CSSProperties}
                title={`${seg.label}: ${seg.value}`}
              />
            );
          })}
        </div>
        {showLabel && (
          <div className="flex items-center gap-4 flex-wrap">
            {segments.map((seg, i) => {
              const bg = segmentColors[seg.color] || seg.color;
              return (
                <div key={i} className="flex items-center gap-1.5">
                  <div className="w-1.5 h-1.5 rounded-full" style={{ background: bg }} />
                  <span className="text-2xs" style={{ color: 'var(--text-muted)' }}>
                    {seg.label} ({seg.value})
                  </span>
                </div>
              );
            })}
          </div>
        )}
      </div>
    );
  }

  return (
    <div
      className={`w-full ${sizeH[size]} rounded-full overflow-hidden`}
      style={{ background: 'var(--border-subtle)' }}
    >
      <div
        className={`${sizeH[size]} rounded-full ${animated ? 'transition-all duration-700' : ''}`}
        style={{
          width: `${Math.min(100, Math.max(0, value))}%`,
          background: 'var(--text-secondary)',
        }}
      />
    </div>
  );
};
