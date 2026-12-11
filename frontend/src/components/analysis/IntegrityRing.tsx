import React, { useEffect, useState } from 'react';
import { useLanguage } from '../../contexts/LanguageContext';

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
  const { t } = useLanguage();
  const [animatedScore, setAnimatedScore] = useState(0);

  useEffect(() => {
    const timeout = setTimeout(() => {
      const start = performance.now();
      const duration = 900;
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
    }, 100);
    return () => clearTimeout(timeout);
  }, [score]);

  const radius = (size - strokeWidth) / 2;
  const circumference = 2 * Math.PI * radius;
  const strokeDashoffset = circumference - (animatedScore / 100) * circumference;

  const getTheme = (s: number) => {
    if (s >= 80) return { stroke: 'var(--status-verified)',     text: 'var(--status-verified)' };
    if (s >= 65) return { stroke: 'var(--status-suspicious)',  text: 'var(--status-suspicious)' };
    if (s >= 50) return { stroke: 'var(--status-suspicious)',  text: 'var(--status-suspicious)' };
    return           { stroke: 'var(--status-hallucinated)', text: 'var(--status-hallucinated)' };
  };

  const theme = getTheme(score);

  return (
    <div className="relative inline-flex items-center justify-center" style={{ width: size, height: size }}>
      <svg
        className="transform -rotate-90"
        width={size}
        height={size}
      >
        {/* Track */}
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          stroke="var(--border-subtle)"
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
          style={{ transition: 'stroke-dashoffset 0.05s linear' }}
        />
      </svg>

      {/* Center text — scales with size prop */}
      <div className="absolute inset-0 flex flex-col items-center justify-center text-center" style={{ overflow: 'hidden' }}>
        <span
          className={`font-bold leading-none tabular-nums ${
            size < 60
              ? 'text-xs'
              : size < 90
              ? 'text-base'
              : 'text-2xl stat-number'
          }`}
          style={{ color: theme.text }}
        >
          {animatedScore}%
        </span>
        {size >= 60 && (
          <span
            className="font-medium uppercase tracking-wider mt-0.5"
            style={{ fontSize: size < 90 ? '9px' : '10px', color: 'var(--text-xmuted)' }}
          >
            {t('common.score')}
          </span>
        )}
      </div>
    </div>
  );
};
