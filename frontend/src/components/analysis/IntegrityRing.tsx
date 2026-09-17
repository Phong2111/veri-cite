import React, { useEffect, useState } from 'react';

interface IntegrityRingProps {
  score: number; // 0 to 100
  size?: number;
  strokeWidth?: number;
}

export const IntegrityRing: React.FC<IntegrityRingProps> = ({
  score,
  size = 120,
  strokeWidth = 10,
}) => {
  const [animatedScore, setAnimatedScore] = useState(0);

  useEffect(() => {
    const timeout = setTimeout(() => {
      const start = performance.now();
      const duration = 1000;
      const target = Math.min(Math.max(score, 0), 100);

      const animate = (now: number) => {
        const elapsed = now - start;
        const progress = Math.min(elapsed / duration, 1);
        // Ease out cubic
        const eased = 1 - Math.pow(1 - progress, 3);
        setAnimatedScore(Math.round(eased * target));
        if (progress < 1) requestAnimationFrame(animate);
      };

      requestAnimationFrame(animate);
    }, 150);
    return () => clearTimeout(timeout);
  }, [score]);

  const radius = (size - strokeWidth) / 2;
  const circumference = 2 * Math.PI * radius;
  const strokeDashoffset = circumference - (animatedScore / 100) * circumference;

  const getTheme = (s: number) => {
    if (s >= 80) return { stroke: '#10b981', glow: '#10b981', text: '#34d399', label: 'Excellent' };
    if (s >= 65) return { stroke: '#3b82f6', glow: '#3b82f6', text: '#60a5fa', label: 'Good' };
    if (s >= 50) return { stroke: '#f59e0b', glow: '#f59e0b', text: '#fbbf24', label: 'Warning' };
    return { stroke: '#f43f5e', glow: '#f43f5e', text: '#fb7185', label: 'Critical' };
  };

  const theme = getTheme(animatedScore);

  return (
    <div className="relative inline-flex items-center justify-center" style={{ width: size, height: size }}>
      <svg
        className="transform -rotate-90"
        width={size}
        height={size}
        style={{ filter: `drop-shadow(0 0 8px ${theme.glow}30)` }}
      >
        {/* Track */}
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          stroke="rgba(255,255,255,0.06)"
          strokeWidth={strokeWidth}
          fill="transparent"
        />
        {/* Progress arc */}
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
        />
      </svg>

      {/* Center text */}
      <div className="absolute inset-0 flex flex-col items-center justify-center text-center">
        <span className="stat-number text-2xl" style={{ color: theme.text }}>
          {animatedScore}%
        </span>
        <span className="text-2xs font-bold uppercase tracking-wider mt-0.5" style={{ color: 'rgba(100,116,139,0.8)' }}>
          Integrity
        </span>
      </div>
    </div>
  );
};
