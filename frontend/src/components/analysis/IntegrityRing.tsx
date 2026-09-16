import React from 'react';

interface IntegrityRingProps {
  score: number; // 0 to 100
  size?: number; // diameter in px
  strokeWidth?: number;
}

export const IntegrityRing: React.FC<IntegrityRingProps> = ({
  score,
  size = 120,
  strokeWidth = 10,
}) => {
  const radius = (size - strokeWidth) / 2;
  const circumference = 2 * Math.PI * radius;
  const clampedScore = Math.min(Math.max(score, 0), 100);
  const strokeDashoffset = circumference - (clampedScore / 100) * circumference;

  const getColor = (s: number) => {
    if (s >= 80) return { stroke: '#10b981', text: 'text-emerald-700', bg: '#ecfdf5' };
    if (s >= 65) return { stroke: '#f59e0b', text: 'text-amber-700', bg: '#fffbeb' };
    return { stroke: '#f43f5e', text: 'text-rose-700', bg: '#fff1f2' };
  };

  const theme = getColor(clampedScore);

  return (
    <div className="relative inline-flex items-center justify-center" style={{ width: size, height: size }}>
      <svg className="transform -rotate-90" width={size} height={size}>
        {/* Track */}
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          stroke="#f1f5f9"
          strokeWidth={strokeWidth}
          fill="transparent"
        />
        {/* Progress Value */}
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          stroke={theme.stroke}
          strokeWidth={strokeWidth}
          strokeDasharray={circumference}
          strokeDashoffset={strokeDashoffset}
          strokeLinecap="round"
          fill="transparent"
          className="transition-all duration-1000 ease-out"
        />
      </svg>
      {/* Centered Score Label */}
      <div className="absolute inset-0 flex flex-col items-center justify-center text-center">
        <span className={`text-2xl font-black tracking-tight ${theme.text}`}>
          {Math.round(clampedScore)}%
        </span>
        <span className="text-2xs font-semibold uppercase tracking-wider text-slate-400">
          Integrity
        </span>
      </div>
    </div>
  );
};
